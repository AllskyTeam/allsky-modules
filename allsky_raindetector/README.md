# Detect Rain - YOLO

|             |                      |
|-------------|----------------------|
| **Status**  | Experimental         |
| **Level**   | Beginner             |
| **Runs In** | Daytime Capture, Nighttime Capture |

This module detects raindrops on the camera lens using a YOLO model converted to the **NCNN** format. It is designed for lightweight and fast inference on Raspberry Pi, while preserving the same detection logic used in the PyTorch/Ultralytics version.


## Accessible Variables

```json
{
    "AS_YOLORAINDETECTED": true, 
    "AS_YOLOFIRSTDROP": "18 Aug 2025, 14:32"
}
```

- `AS_YOLORAINDETECTED`: `true`, `false`, or `pending`  
- `AS_YOLOFIRSTDROP`: Timestamp of first raindrop
