import time
import cv2
from webeyetrack import WebEyeTrack, WebEyeTrackConfig
from webeyetrack.data_protocols import TrackingStatus
from webeyetrack.webeyetrack import KalmanFilterConfig
from calibrate import calibrate_point
from bells import Bells
import numpy as np

#The screen Width and height is set to my Macbook Pro 14 inch 
SCREEN_W, SCREEN_H = 1728, 1117
SCREEN_W_CM, SCREEN_H_CM = 34.5, 22.3
needs_calibration = True

#Create web eye tracker with set dimensions set above
from webeyetrack.webeyetrack import KalmanFilterConfig

tracker = WebEyeTrack(WebEyeTrackConfig(
    screen_px_dimensions=(SCREEN_W, SCREEN_H),
    screen_cm_dimensions=(SCREEN_W_CM, SCREEN_H_CM),
    kalman_config=KalmanFilterConfig(process_noise=1e-3),
))

#create bells with the according pixel size
bells = Bells(SCREEN_W, SCREEN_H)
# last open-eye gaze x (middle of screen), previous blink state
x, was_closed = SCREEN_W // 2, False

#camera from cv2
cam = cv2.VideoCapture(0)

#open "mirror camera" window with cv2
cv2.namedWindow("GazeBells", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("GazeBells", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

# oval half-width, half-height
GUIDE_CENTER = (SCREEN_W // 2, SCREEN_H // 2)
GUIDE_AXES = (int(SCREEN_H * 0.17), int(SCREEN_H * 0.24))

def wait_for_head(message="Put your head in the oval"):
    """
    Function to take charge of the question "is the head in the correct place".
    Takes in message to display.
    Returns bool based on the validity of the face being in the oval.
    This is needed so that we have the best head placement for the calibration stage. 
    (found out through trial and error)
    """
    
    in_since = None
    while True:
        #read frame
        ok, frame = cam.read()
        
        if not ok:
            #failed to receive frame
            continue
        
        #succeeded
        #use the webeyetrack repo to check the status and gaze of the head
        status, gaze, _ = tracker.process_frame(frame)
        
        #"mirror screen" window
        mirror = cv2.resize(cv2.flip(frame, 1), (SCREEN_W, SCREEN_H))

        #we are "good" if the trackingstatus is a success and the face is in the oval guide
        good = status == TrackingStatus.SUCCESS and face_in_guide(gaze)
        if good:
            #start the "timer" to know "inside the oval since time x"
            in_since = in_since or time.time()
        else:
            #face not in oval
            in_since = None

        #color based on success
        color = (0, 255, 0) if good else (255, 255, 255)
        
        #message based on success
        text = "Hold still..." if good else message
        
        #display the oval, message (text variable depending on success) and the mirror
        cv2.ellipse(mirror, GUIDE_CENTER, GUIDE_AXES, 0, 0, 360, color, 4)
        cv2.putText(mirror, text, (40, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)
        cv2.imshow("GazeBells", mirror)

        #this means pressing esc
        if cv2.waitKey(1) == 27:
            return False
        #if face is in oval, and it has so for more than 1.5 seconds:
        if in_since and time.time() - in_since > 1.5:
            #face is in oval for 1.5 seconds. great!
            return True
        
def face_in_guide(gaze):
    """
    Function to know if the face is in the destined area (shown by oval)
    input is the "gaze" received by the webeyetracker.
    Specifically it reads the facial landmark points from your face to
    know where your face is. returns true if face is in destined area with correct 
    "size" (how close your face is)
    """
    # Find the face center and width in mirror pixels
    lm = gaze.facial_landmarks
    fx = (1 - lm[:, 0].mean()) * SCREEN_W
    fy = lm[:, 1].mean() * SCREEN_H
    face_w = (lm[:, 0].max() - lm[:, 0].min()) * SCREEN_W

    # Check if the face center is inside the inner oval
    dx = (fx - GUIDE_CENTER[0]) / GUIDE_AXES[0]
    dy = (fy - GUIDE_CENTER[1]) / GUIDE_AXES[1]
    centered = dx**2 + dy**2 < 0.25
    
    # Check if face width is within 20% of the guide width.
    good_size = 0.8 < face_w / (2 * GUIDE_AXES[0]) < 1.2
    return centered and good_size




"""
Main loop of the project starts here.
"""
#while not pressing esc
while True:
    #calibration
    if needs_calibration:
        if not wait_for_head():
            #if we press esc, wait_for_head returns false. then it would break the while loop and end the program.
            break

        tracker.calib_data = {k: [] for k in tracker.calib_data}
        results, targets = [], []
        aborted = False

        #starting calibration
        for rep in range(2):
            #we calibrate using 5 unique points (split equally onto the screen), 
            #randomly ordered, and repeating that process 2 times.
            xs = np.linspace(-0.4, 0.4, 5)
            #5 points set
            np.random.shuffle(xs)
            #shuffle the points
            for x in xs:
                #per point observed
                best3 = calibrate_point(tracker, cam, x, 0, SCREEN_W, SCREEN_H, face_in_guide)
                #basically:
                #1. get many readings from ~1.5 second photos of your eye
                #2. find valid readings (eyes open, valid reading from WET)
                #3. from those valid readings, find median eye gaze location
                #4. get best3 readings by the 3 readings closest to median
                if best3 is None:
                    aborted = True
                    break
                results += best3
                targets += [[x, 0]] * len(best3)
                
            if aborted:
                #failed, break the 2 repetition loop
                break

        if aborted:
            #if head did not stay in the middle during calibration
            wait_for_head("Head left the oval - move back in to restart")
            #restart calibration
            continue

        if len(results) >= 18:
            #enough results for calibration
            tracker.adapt_from_gaze_results(results, np.array(targets),
                                            affine_transform=True, steps_inner=3, inner_lr=3e-5)
            #adapt tracker based on new calibration dataset
            
        needs_calibration = False
    
    #FINISHED CALIBRATION
    #ok is status, frame is frame captured by cam
    ok, frame = cam.read()
    if not ok:
        break
    
    
    #process current frame from cam to web eye tracker
    status, gaze, _ = tracker.process_frame(frame)
    #resize the cv2 to the screenw and h so that it has the same dimensions as the tracker
    mirror = cv2.resize(cv2.flip(frame, 1), (SCREEN_W, SCREEN_H))
    
    #Put the bell visuals on
    bells.draw(mirror)

    #if sucessfully tracking
    if status == TrackingStatus.SUCCESS:
        closed = gaze.gaze_state == 'closed'
        if closed and not was_closed:
            #eyes are closed, so strike bell based on eye location
            bells.strike(int(np.clip(x * 5 // SCREEN_W, 0, 4)))
        was_closed = closed
        
        #
        #if eyes are not closed, update location variables x and y.
        if not closed:
            x = int((gaze.norm_pog[0] + 0.5) * SCREEN_W)
            y = int((gaze.norm_pog[1] + 0.5) * SCREEN_H)

            #tracker circle for current testing
            # cv2.circle(mirror, (x, y), 15, (0, 0, 255), -1)

    #face is in guide (oval) and tracking well
    ok_position = status == TrackingStatus.SUCCESS and face_in_guide(gaze)
    # green or white
    color = (0, 255, 0) if ok_position else (255, 255, 255)
    cv2.ellipse(mirror, GUIDE_CENTER, GUIDE_AXES, 0, 0, 360, color, 4)
    cv2.imshow("GazeBells", mirror)
    
    key = cv2.waitKey(1)
    #esc breaks the program (exits)
    if key == 27:          
        break
    if key == ord('r'):    
        # R = recalibrate!!!!!
        needs_calibration = True


#if escape is prssed 
cam.release()
cv2.destroyAllWindows()