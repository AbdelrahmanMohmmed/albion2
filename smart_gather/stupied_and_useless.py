import pyautogui
import time
import os

CONFIDENCE_LEVEL = 0.66
GATHER_TIME = 12
RESOURCE_FOLDER = "photos"
OBJECT_FOLDER = "object"
OFFSET_LEFT = 50
SCAN_DELAY = 1

pyautogui.FAILSAFE = True


def safe_locate(image):
    try:
        return pyautogui.locateOnScreen(image, confidence=CONFIDENCE_LEVEL)
    except:
        return None


def load_images(folder):
    return [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.endswith((".png", ".jpg", ".jpeg"))
    ]


def return_to_object(object_images):
    print("Searching for object to return to...")

    while True:
        for obj_img in object_images:
            loc = safe_locate(obj_img)

            if loc:
                target_x = loc.left - OFFSET_LEFT
                target_y = loc.top + loc.height // 2

                print(f"Object found. Returning to ({target_x}, {target_y})")
                pyautogui.click(target_x, target_y)
                time.sleep(1)
                return  # stop when object found

        print("Object not found... retrying")
        time.sleep(1)


def auto_gather():
    print("Switch to game window...")
    time.sleep(3)

    resource_images = load_images(RESOURCE_FOLDER)
    object_images = load_images(OBJECT_FOLDER)

    print(f"Loaded {len(resource_images)} resource images")
    print(f"Loaded {len(object_images)} object images")

    while True:
        found_resource = False

        for res_img in resource_images:
            res_loc = safe_locate(res_img)

            if res_loc:
                print("Resource found. Gathering...")
                pyautogui.click(pyautogui.center(res_loc))
                time.sleep(GATHER_TIME)

                # MUST return to object before next scan
                return_to_object(object_images)

                found_resource = True
                break

        if not found_resource:
            print("No resource found... scanning again")
            time.sleep(SCAN_DELAY)


if __name__ == "__main__":
    auto_gather()
