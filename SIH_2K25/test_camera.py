#!/usr/bin/env python3
"""
Camera Test Script
Quick test to check if camera is working
"""

import cv2
import sys

def test_camera():
    """Test camera functionality"""
    print("🔍 Testing camera access...")
    
    # Try different backends
    backends = [
        (cv2.CAP_DSHOW, "DirectShow"),
        (cv2.CAP_MSMF, "Media Foundation"),
        (cv2.CAP_ANY, "Any available")
    ]
    
    working_cameras = []
    
    for backend_id, backend_name in backends:
        print(f"\n📹 Testing {backend_name} backend...")
        
        for i in range(3):
            try:
                print(f"   Trying camera index {i}...")
                cap = cv2.VideoCapture(i, backend_id)
                
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        height, width = frame.shape[:2]
                        print(f"   ✅ Camera {i} works! Resolution: {width}x{height}")
                        working_cameras.append((i, backend_name, width, height))
                    else:
                        print(f"   ❌ Camera {i} opened but can't read frames")
                else:
                    print(f"   ❌ Camera {i} failed to open")
                
                cap.release()
                
            except Exception as e:
                print(f"   ❌ Camera {i} error: {e}")
    
    print("\n" + "="*50)
    if working_cameras:
        print("✅ WORKING CAMERAS FOUND:")
        for cam_id, backend, width, height in working_cameras:
            print(f"   Camera {cam_id} ({backend}): {width}x{height}")
        print("\n🎉 Your camera should work with the web app!")
    else:
        print("❌ NO WORKING CAMERAS FOUND!")
        print("\n🔧 Troubleshooting steps:")
        print("1. Check camera is connected")
        print("2. Close other apps using camera (Zoom, Teams, Skype, etc.)")
        print("3. Try unplugging and reconnecting camera")
        print("4. Check Windows camera permissions:")
        print("   Settings > Privacy > Camera > Allow apps to access camera")
        print("5. Try a different camera if available")
    
    print("="*50)

def quick_camera_test():
    """Quick test with camera preview window"""
    print("\n🎥 Quick camera preview test...")
    print("Press 'q' to quit the preview window")
    
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("❌ Cannot open camera for preview")
        return
    
    print("✅ Camera preview starting...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Can't receive frame")
            break
        
        cv2.imshow('Camera Test - Press Q to quit', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Camera preview ended")

if __name__ == "__main__":
    print("🎯 Camera Diagnostic Tool")
    print("=" * 50)
    
    # Basic camera test
    test_camera()
    
    # Ask for preview test
    try:
        response = input("\n🤔 Want to test camera preview window? (y/n): ").lower()
        if response == 'y':
            quick_camera_test()
    except KeyboardInterrupt:
        print("\n👋 Test cancelled")
    
    print("\n✨ Camera test completed!")
