# GazeBells_Public_Repo

## Summary

> An virtual replacement for the handbells, meant for the physically disabled that wants to participate in a special education music therapy setting. Uses [WebEyeTrack](https://github.com/RedForestAI/WebEyeTrack) as base for gaze estimation and calibration using the standard laptop webcam. 

## Why I Made This Program

This idea originally came to me when I was working at a rehabilitation school - a school for the disabled. I personally worked in grades 1 to 3. 

Handbell exercises were extremely common in these classrooms. Not only is it a simple instrument to play, it also encourages physical activity by shaking the instrument (especially targeted towards students who need upper body rehabilitation), and also encourages social interactions. Not only does it encourage this in call-and-response exercises with the music therapist, it also encourages it by having to require teamwork to play any song - after all, one handbell cannot play a song.

However, I noticed several limitations, and I propose this project to help with those limitations. 

### Limitation 1: Students with more severe physical disabilities are left out.

Usually, in classroom settings like the one I worked in, the students are not placed in classes by their disability types or severity. Instead, they are placed by year, rarely divided. This leads to the students having wildly different capabilities and limitations, especially on the physical end. 

When the more physically capable students are doing the handbell exercise, the other students are often left out, or have to completely rely on the school staff to play (ie: the staff holds their hand while holding the handbell with the same hand, and shakes it). 

The GazeBell solves this limitation by being completely operated by your "gaze"- your eye movements. Many of the students I worked with had limitations with their neck movement, not just the arms. They will now be able to join the bell exercises by playing with their eyes and blinking. 

### Limitation 2: The exercise most often requires 1-on-1 care with the students.

As noted above, many exercises require 1-on-1 care with the students, especially with the handbell exercises. More often than not, there is a staff shortage - it is difficult to have 7 staff members for a class. 

As the GazeBell is operated by the student's eyes, additional staff is not needed to help them play. Even the calibration step of the program can be run without pressing a single button. The program will need only the initial setup the place the student's face in the correct space of the screen. 

### Limitation 3: Price.

Handbells are not cheap. And playing different songs mean different scales, more notes, and more handbells to buy. This does not concern only the handbells - this concerns most instruments in a school setting. 

The GazeBell is a completely free program. also, by switching out the audio files in /assets, one can easily switch out instruments to different instruments.

Contrary to similar projects and products out there, it is completely open source, free, and uses a standard laptop webcam instead of a dedicated eye tracker camera or a high-quality external webcam.

## How It Works
This portion will be written in a high level, broad overview. I wrote specific comments for functions and code in the repository.

### Head Placement

Although the GazeBell does not require a specific placement of the head, I realized that the program captures your eye movement better if the head is placed in a certain distance from the screen. 

Through trial and error, I drew the oval that best places the head for the eye tracker. 

The program only begins if the program realizes the face is placed within this oval. After a few seconds, calibration begins. While calibrating, if the face moves again, the calibration stops, and it must be done again. 

Moving the head after calibration does not stop the program, however.

It is advised to not move the head during the use of the program. This involves moving, tilting, and rotating. 

### Calibration

This is one of the core parts of the program. Before the program begins, the code must collect samples of the eye gaze coordinates from the user so that it can best represent where the user is looking. It does it so in these steps:

1. The user is instructed to place their head on the oval.
2. A dot is placed on a screen, in 1 of 5 possible locations. These 5 locations are horizontally evenly divided sections of the screen. 
3. The user is told to look at the placed dot, for about 2.5 seconds, without moving their head and using only their eyes. 
4. The code captures the eyes for about 1.5 seconds. (1 second at the start removed to account for eye settling time)
5. From the captured coordinates, we gather the "valid" sets - meaning the eyes were not closed, and the eyes were tracked successfully.
6. From the valid set, calculate the median eye placement for this set. 
7. Gather the top 3 data that is the nearest to the median. 
8. Repeat this process for each of the 5 sections, repeated 2 times per section.


### Playing the Instrument

Look at the bell you want to "hit", and blink to play!

## How To Use It Yourself

You’ll need an Apple Silicon Mac with Git, a webcam, and a native ARM64 version of Python 3.10 available as `python3.10`.

### Download and install

Run these commands once in Terminal:

```bash
git clone https://github.com/Brian-han77/GazeBells_Public_Repo.git
cd GazeBells_Public_Repo
bash setup.sh
```

### Download the bell files

Download the [school handbell 3D model](https://www.cgtrader.com/free-3d-models/various/various-models/school-handbell-3d-model), extract the OBJ file, create an empty folder `assets/raw/` and place it in it as `obj_bell.obj`.

### Launch and play

From the project folder, run:

```bash
.venv/bin/python main.py
```

### How to change the instrument

Simply change the files assets/bell_sounds/bell_C.wav ~ bell_G.wav to 5 sounds of your choosing! You must keep the name of the files, however, unless the user wants to change the code.

## Credits

GazeBells uses [WebEyeTrack](https://github.com/RedForestAI/WebEyeTrack) for gaze estimation and calibration. Thanks to the WebEyeTrack authors and contributors.

3D bell model: [School handbell 3D model](https://www.cgtrader.com/free-3d-models/various/various-models/school-handbell-3d-model) from CGTrader.

Davalos, Eduardo, Yike Zhang, Namrata Srivastava, Yashvitha Thatigotla, Jorge A. Salas, Sara McFadden, Sun-Joo Cho, Amanda Goodwin, Ashwin TS, and Gautam Biswas. "WebEyeTrack: Scalable Eye-Tracking for the Browser via On-Device Few-Shot Personalization." Preprint, arXiv, August 27, 2025. https://doi.org/10.48550/arXiv.2508.19544.
