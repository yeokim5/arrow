import keyboard
import time
import sys
import threading
import atexit

# Global flag to control script execution
running = True
script_enabled = True

# Track the hotkey state
is_hotkey_active = False
suppressed_keys = set()

# Define the toggle key
TOGGLE_KEY = 'scroll lock'  # ScrollLock key to toggle the script on/off

# Define the activation key
ACTIVATION_KEY = 'caps lock'  # Changed from 'right alt' to 'caps lock'

def send_key_event_enhanced(key_code, is_press=True, with_shift=False, with_ctrl=False):
    """Enhanced key event sending with multiple methods for better compatibility"""
    try:
        import ctypes
        from ctypes import wintypes
        
        # Windows API constants
        KEYEVENTF_KEYUP = 0x0002
        KEYEVENTF_EXTENDEDKEY = 0x0001
        
        # Virtual key codes
        VK_LEFT = 0x25
        VK_UP = 0x26
        VK_RIGHT = 0x27
        VK_DOWN = 0x28
        VK_HOME = 0x24
        VK_END = 0x23
        VK_PRIOR = 0x21  # Page Up
        VK_NEXT = 0x22   # Page Down
        VK_CONTROL = 0x11
        VK_SHIFT = 0x10
        
        user32 = ctypes.windll.user32
        
        # Method 1: Try keybd_event (system-wide input injection)
        try:
            # Press modifier keys first
            if with_shift:
                user32.keybd_event(VK_SHIFT, 0, 0, 0)
            if with_ctrl:
                user32.keybd_event(VK_CONTROL, 0, 0, 0)
            
            # Press the target key
            if is_press:
                # Check if it's an extended key (arrow keys, page up/down, home/end)
                if key_code in [VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN, VK_HOME, VK_END, VK_PRIOR, VK_NEXT]:
                    user32.keybd_event(key_code, 0, KEYEVENTF_EXTENDEDKEY, 0)
                else:
                    user32.keybd_event(key_code, 0, 0, 0)
            else:
                # Release the target key
                if key_code in [VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN, VK_HOME, VK_END, VK_PRIOR, VK_NEXT]:
                    user32.keybd_event(key_code, 0, KEYEVENTF_KEYUP | KEYEVENTF_EXTENDEDKEY, 0)
                else:
                    user32.keybd_event(key_code, 0, KEYEVENTF_KEYUP, 0)
            
            # Release modifier keys
            if with_ctrl:
                user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
            if with_shift:
                user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
            
            return True
            
        except Exception as e1:
            print(f"keybd_event failed: {e1}")
            
            # Method 2: Try SendInput (more modern approach)
            try:
                # Define INPUT structure
                PUL = ctypes.POINTER(ctypes.c_ulong)
                
                class KeyBdInput(ctypes.Structure):
                    _fields_ = [("wVk", ctypes.c_ushort),
                               ("wScan", ctypes.c_ushort),
                               ("dwFlags", ctypes.c_ulong),
                               ("time", ctypes.c_ulong),
                               ("dwExtraInfo", PUL)]
                
                class HardwareInput(ctypes.Structure):
                    _fields_ = [("uMsg", ctypes.c_ulong),
                               ("wParamL", ctypes.c_short),
                               ("wParamH", ctypes.c_ushort)]
                
                class MouseInput(ctypes.Structure):
                    _fields_ = [("dx", ctypes.c_long),
                               ("dy", ctypes.c_long),
                               ("mouseData", ctypes.c_ulong),
                               ("dwFlags", ctypes.c_ulong),
                               ("time", ctypes.c_ulong),
                               ("dwExtraInfo", PUL)]
                
                class Input_I(ctypes.Union):
                    _fields_ = [("ki", KeyBdInput),
                               ("mi", MouseInput),
                               ("hi", HardwareInput)]
                
                class Input(ctypes.Structure):
                    _fields_ = [("type", ctypes.c_ulong),
                               ("ii", Input_I)]
                
                # Create input events
                inputs = []
                
                # Add modifier key presses
                if with_shift:
                    extra = ctypes.c_ulong(0)
                    ii_ = Input_I()
                    ii_.ki = KeyBdInput(VK_SHIFT, 0, 0, 0, ctypes.pointer(extra))
                    inputs.append(Input(ctypes.c_ulong(1), ii_))
                
                if with_ctrl:
                    extra = ctypes.c_ulong(0)
                    ii_ = Input_I()
                    ii_.ki = KeyBdInput(VK_CONTROL, 0, 0, 0, ctypes.pointer(extra))
                    inputs.append(Input(ctypes.c_ulong(1), ii_))
                
                # Add main key press
                extra = ctypes.c_ulong(0)
                ii_ = Input_I()
                flags = 0
                if key_code in [VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN, VK_HOME, VK_END, VK_PRIOR, VK_NEXT]:
                    flags |= KEYEVENTF_EXTENDEDKEY
                if not is_press:
                    flags |= KEYEVENTF_KEYUP
                ii_.ki = KeyBdInput(key_code, 0, flags, 0, ctypes.pointer(extra))
                inputs.append(Input(ctypes.c_ulong(1), ii_))
                
                # Add modifier key releases
                if with_ctrl:
                    extra = ctypes.c_ulong(0)
                    ii_ = Input_I()
                    ii_.ki = KeyBdInput(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0, ctypes.pointer(extra))
                    inputs.append(Input(ctypes.c_ulong(1), ii_))
                
                if with_shift:
                    extra = ctypes.c_ulong(0)
                    ii_ = Input_I()
                    ii_.ki = KeyBdInput(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0, ctypes.pointer(extra))
                    inputs.append(Input(ctypes.c_ulong(1), ii_))
                
                # Send the input
                user32.SendInput(len(inputs), (Input * len(inputs))(*inputs), ctypes.sizeof(Input))
                return True
                
            except Exception as e2:
                print(f"SendInput failed: {e2}")
                return False
        
    except Exception as e:
        print(f"Error sending key event: {e}")
        return False

def simulate_arrow_key(direction, with_shift=False, with_ctrl=False):
    """Simulate arrow key press with enhanced system integration"""
    try:
        # Virtual key codes
        key_map = {
            'left': 0x25, 'up': 0x26, 'right': 0x27, 'down': 0x28,
            'home': 0x24, 'end': 0x23, 'page up': 0x21, 'page down': 0x22
        }
        
        if direction not in key_map:
            return False
        
        key_code = key_map[direction]
        
        # Send key press and release
        send_key_event_enhanced(key_code, True, with_shift, with_ctrl)
        time.sleep(0.01)  # Small delay between press and release
        send_key_event_enhanced(key_code, False, with_shift, with_ctrl)
        
        return True
    except Exception as e:
        print(f"Error simulating arrow key: {e}")
        return False

def is_shift_pressed():
    """Check if shift key is currently pressed"""
    return keyboard.is_pressed('shift')

def get_active_window_info():
    """Get information about the active window for debugging"""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        
        hwnd = user32.GetForegroundWindow()
        if hwnd:
            # Get window class name
            class_name = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, class_name, 256)
            
            # Get window title
            title = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, title, 256)
            
            return {
                'hwnd': hwnd,
                'class_name': class_name.value,
                'title': title.value
            }
    except Exception as e:
        print(f"Error getting window info: {e}")
    return None

def handle_hotkey(e):
    """Process key events when hotkey is active."""
    global is_hotkey_active, suppressed_keys
    
    # Only process if the script is enabled
    if not script_enabled:
        return True
    
    key = e.name.lower()
    
    # Handle key activation and deactivation
    if key == ACTIVATION_KEY:
        if e.event_type == keyboard.KEY_DOWN:
            is_hotkey_active = True
            # Debug: Print active window info
            window_info = get_active_window_info()
            if window_info:
                print(f"Active window: {window_info['title']} ({window_info['class_name']})")
        elif e.event_type == keyboard.KEY_UP:
            is_hotkey_active = False
            suppressed_keys.clear()
        return False  # Suppress the caps lock key event to prevent state change
    
    # Process navigation when activation key is held down
    if is_hotkey_active:
        action_map = {
            'i': 'up', 'k': 'down', 'j': 'left', 'l': 'right',
            'u': 'home', 'o': 'end', 'h': 'page up', 'n': 'page down',
            'y': ('left', True), 'p': ('right', True)  # (direction, with_ctrl)
        }
        
        if e.event_type == keyboard.KEY_DOWN and key in action_map:
            action = action_map[key]
            
            # Check if shift is pressed for text selection
            shift_pressed = is_shift_pressed()
            
            if isinstance(action, tuple):
                # Handle actions with Ctrl modifier (like Ctrl+Left/Right)
                direction, with_ctrl = action
                result = simulate_arrow_key(direction, with_shift=shift_pressed, with_ctrl=with_ctrl)
                # print(f"Simulated {direction} with ctrl={with_ctrl}, shift={shift_pressed}, result={result}")
            else:
                # Handle simple arrow keys
                result = simulate_arrow_key(action, with_shift=shift_pressed)
                # print(f"Simulated {action} with shift={shift_pressed}, result={result}")
            
            suppressed_keys.add(key)
            return False  # Suppress keypress so it doesn't type
        
        elif e.event_type == keyboard.KEY_UP and key in suppressed_keys:
            suppressed_keys.remove(key)
            return False
    
    return True

def toggle_script():
    """Toggle the script on/off"""
    global script_enabled
    script_enabled = not script_enabled
    print(f"Script is now {'ENABLED' if script_enabled else 'DISABLED'}")

def emergency_shutdown():
    """Ensure all hooks are removed when exiting"""
    keyboard.unhook_all()
    print("All keyboard hooks removed")

def check_admin_privileges():
    """Check if the script is running with administrator privileges"""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def main():
    """
    Main function to run the script
    """
    print("=== Enhanced Natural Key Navigator (System Level) ===")
    
    # Check admin privileges
    if not check_admin_privileges():
        print("WARNING: Script is not running as administrator.")
        print("For best compatibility with Windows system UI, run as administrator.")
        print("Some system-level interactions may not work properly.")
        print()
    
    print(f"Hold {ACTIVATION_KEY.upper()} and press these keys for navigation:")
    print("- I: Up arrow")
    print("- K: Down arrow")
    print("- J: Left arrow")
    print("- L: Right arrow")
    print("- U: Home")
    print("- O: End")
    print("- H: Page Up")
    print("- N: Page Down")
    print("- Y: Word left (Ctrl+Left)")
    print("- P: Word right (Ctrl+Right)")
    print("")
    print("Text Selection Mode:")
    print("- Hold SHIFT + CAPS LOCK + navigation keys to select text")
    print("  (e.g., Shift + Caps Lock + J/L for selecting text left/right)")
    print("")
    print(f"Press {TOGGLE_KEY.upper()} to toggle the script on/off")
    print("Press Ctrl+C to exit")
    print("")
    print("Note: This enhanced version uses multiple input methods for better Windows compatibility")
    print("Debug information will be printed when navigation is triggered.")
    
    # Register cleanup function
    atexit.register(emergency_shutdown)
    
    try:
        # Register the toggle hotkey
        keyboard.add_hotkey(TOGGLE_KEY, toggle_script)
        
        # Hook the keyboard for navigation, suppressing only handled keys
        keyboard.hook(handle_hotkey, suppress=True)
        
        # Keep the program running
        while True:
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        emergency_shutdown()

if __name__ == "__main__":
    main()