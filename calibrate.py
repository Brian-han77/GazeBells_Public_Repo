import time
import cv2
import numpy as np
from webeyetrack.data_protocols import TrackingStatus

def calibrate_point(tracker, cam, x, y, w, h, face_ok):
    """
    takes in the tracker we use, camera, func for "is face in destined oval", 
    and the xy (normalized dot positions)
    wh (screen size in pixels)
    returns the samples to use for the WET calibration. 
    3 closest to median. [] if fewer than 3 collected, or None if aborted
    """
    
    samples = []
    #keep track of time
    start = time.time()
    last_ok = time.time()

    while time.time() - start < 2.5:
        #calibration is 2.5 seconds each time.
        
        ok, frame = cam.read()
        if not ok:
            continue

        status, gaze, _ = tracker.process_frame(frame)

        #abort if head is out of the oval for more than 0.5s/tracking fails for more than 0.5 seconds
        if status == TrackingStatus.SUCCESS and face_ok(gaze):
            last_ok = time.time()
        elif time.time() - last_ok > 0.5:
            return None

        #if tracking is working, gaze says eyes are open, and it has been 1 second since tracking
        #we do the one second delay because it takes a bit of time for the eyes to move and adjust to the new dot
        #in calibration. so, eyes are calibration tracked for about 1.5 seconds total.
        if status == TrackingStatus.SUCCESS and gaze.gaze_state == 'open' and time.time() - start > 1:
            samples.append(gaze)

        #showing the dots to follow
        screen = np.zeros((h, w, 3), np.uint8)
        cv2.circle(screen, (int((x + .5) * w), int((y + .5) * h)), 20, (255, 255, 255), -1)
        cv2.imshow("GazeBells", screen)
        cv2.waitKey(1)

    print(x, y, len(samples))

    if len(samples) < 3:
        return []

    #pogs is the x and y coordinates for each sample.
    #pog == points of gaze
    pogs = np.array([s.norm_pog for s in samples])
    #then we get the median of the pogs
    median = np.median(pogs, axis=0)
    #we order the pogs based on how close it is to the median
    order = np.argsort(np.linalg.norm(pogs - median, axis=1))
    #send top 3
    return [samples[i] for i in order[:3]]