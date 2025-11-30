import random
import sys
import time
import pynput
import threading
import rpaudio

# Get user command line parry key
if len(sys.argv) < 2:
    print("Usage: python parry.py <parry_key>")
    exit(1)

PARRY_KEY = sys.argv[1]
print("Parry key set to:", PARRY_KEY)

# GLOBALS
PARRY_WINDOW = 0.5
kill_audio = False
melee_sound_path = "audio/heavy_melee.wav"
correct_sound_path = "audio/correct_ding.wav"
incorrect_sound_path = "audio/incorrect_buzzer.wav"

shared_context = {"parry_pressed" : False, "start_time" : 0.0}
lock = threading.Lock()

def play_audio(AUDIO_FILE):
    local_kill = False

    def on_audio_stop():
        nonlocal local_kill
        local_kill = True

    handler = rpaudio.AudioSink(callback=on_audio_stop).load_audio(AUDIO_FILE)

    handler.set_volume(0.3)
    handler.play()

    while not local_kill:
        time.sleep(0.01)

def on_press(key):
    global shared_context
    global PARRY_KEY
    global PARRY_WINDOW
    global correct_sound_path
    global incorrect_sound_path

    # Ignore special keys (Shift, Ctrl, arrows, etc.)
    try:
        k = key.char
        if k is None:
            return
    except AttributeError:
        return

    if k != PARRY_KEY:
        return

    with lock:
        parry_pressed = shared_context["parry_pressed"]

    if key.char == PARRY_KEY and not parry_pressed:
        try:
            with lock:
                start_time = shared_context["start_time"]
                shared_context["parry_pressed"] = True

            end_time = time.time()

            interval_duration = end_time - start_time
            print("Time it took you to press your parry key: " + str(interval_duration))
            if (interval_duration <= PARRY_WINDOW):
                play_audio(correct_sound_path)
            else:
                play_audio(incorrect_sound_path)
        except AttributeError:
            print("Error with key press")




def __main__():
    global melee_sound_path
    global shared_context
    global PARRY_WINDOW

    listener = pynput.keyboard.Listener(on_press=on_press)
    listener.start()

    # MAIN LOOP
    while True:
        interval_timer = random.randint(6, 60) # Seconds
        time.sleep(interval_timer)

        with lock:
            shared_context["parry_pressed"] = False
            shared_context["start_time"] = time.time()

        play_audio(melee_sound_path)


__main__()