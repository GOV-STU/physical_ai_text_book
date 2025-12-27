# 17. Voice to Text with Whisper

## Introduction

Automatic speech recognition (ASR) forms a critical component of Vision-Language-Action systems, enabling robots to understand spoken commands and engage in natural language interaction. OpenAI's Whisper model represents a significant advancement in ASR technology, offering robust performance across multiple languages and acoustic conditions. This chapter explores the integration of Whisper with robotics applications, focusing on real-time speech recognition, noise robustness, and multimodal integration.

## Learning Objectives

- Understand the architecture and capabilities of Whisper for speech recognition
- Configure Whisper for real-time robotic applications
- Implement noise reduction and acoustic optimization techniques
- Integrate speech recognition with robotic command systems
- Evaluate the performance and limitations of Whisper in robotics contexts

## Conceptual Foundations

### Automatic Speech Recognition in Robotics

Speech recognition in robotics involves:

- **Real-time Processing**: Converting speech to text with minimal latency
- **Acoustic Robustness**: Handling environmental noise and robot-generated sounds
- **Command Interpretation**: Understanding context-specific robotic commands
- **Multimodal Integration**: Combining speech with visual and other sensory inputs
- **Error Handling**: Managing recognition errors and requesting clarifications

### Whisper Architecture

Whisper's key features include:

- **Transformer-based Model**: Encoder-decoder architecture for sequence processing
- **Multilingual Support**: Training on multiple languages simultaneously
- **Robustness**: Performance across various acoustic conditions
- **Large-scale Training**: Training on diverse, extensive datasets
- **End-to-End Processing**: Direct conversion from audio to text

### Robotics-Specific Considerations

Speech recognition for robotics requires:

- **Low Latency**: Fast response for interactive applications
- **Continuous Recognition**: Processing ongoing speech streams
- **Keyword Spotting**: Identifying wake words and important commands
- **Noise Adaptation**: Handling robot motors, fans, and environmental noise
- **Vocabulary Specialization**: Optimizing for robot-specific commands and terminology

## Technical Explanation

### Whisper Model Architecture

Whisper employs:
- **Audio Encoder**: Converts audio signals to high-level representations
- **Text Decoder**: Generates text from encoded representations
- **Cross-Attention**: Mechanism for connecting audio and text modalities
- **Language Modeling**: Context-aware text generation

### Audio Preprocessing

For robotics applications:
- **Noise Reduction**: Filtering environmental and robot-generated noise
- **Audio Enhancement**: Improving signal-to-noise ratio
- **Format Conversion**: Converting to Whisper-compatible audio formats
- **Real-time Streaming**: Processing continuous audio streams

### Integration with Robotic Systems

Integration considerations:
- **Audio Capture**: Microphone array configuration and placement
- **Processing Pipeline**: Real-time audio-to-text conversion
- **Command Parsing**: Extracting actionable commands from recognized text
- **Response Generation**: Formulating appropriate robot responses

## Practical Examples

```
# Example: Whisper integration with robotic system
import torch
import whisper
import pyaudio
import numpy as np
import queue
import threading
import time
from collections import deque

class RoboticWhisperSystem:
    def __init__(self, model_size="base", device="cuda" if torch.cuda.is_available() else "cpu"):
        # Load Whisper model
        self.model = whisper.load_model(model_size, device=device)
        self.device = device

        # Audio configuration
        self.rate = 16000  # Sample rate
        self.chunk = 1024  # Audio chunk size
        self.format = pyaudio.paInt16
        self.channels = 1

        # Audio stream parameters
        self.audio_queue = queue.Queue()
        self.transcription_queue = queue.Queue()
        self.is_listening = False

        # Command vocabulary for robotics
        self.robot_commands = {
            "move forward", "move backward", "turn left", "turn right",
            "stop", "pick up", "place down", "go to", "come here",
            "what do you see", "help me", "wait", "continue"
        }

        # Initialize audio stream
        self.audio = pyaudio.PyAudio()
        self.stream = None

        print(f"Whisper model loaded on {device}")
        print(f"Ready to recognize speech for robotic commands")

    def audio_callback(self, in_data, frame_count, time_info, status):
        """Callback function for audio stream"""
        self.audio_queue.put(in_data)
        return (None, pyaudio.paContinue)

    def start_listening(self):
        """Start the audio capture and transcription process"""
        # Open audio stream
        self.stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk,
            stream_callback=self.audio_callback
        )

        self.is_listening = True
        self.stream.start_stream()

        # Start transcription thread
        self.transcription_thread = threading.Thread(target=self.transcription_worker)
        self.transcription_thread.daemon = True
        self.transcription_thread.start()

        print("Listening for commands...")

    def stop_listening(self):
        """Stop the audio capture and transcription process"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.is_listening = False
        self.audio.terminate()

    def transcription_worker(self):
        """Background thread for processing audio and generating transcriptions"""
        audio_buffer = b""
        buffer_duration = 5.0  # Process every 5 seconds of audio

        while self.is_listening:
            try:
                # Collect audio data
                audio_data = self.audio_queue.get(timeout=1.0)
                audio_buffer += audio_data

                # Calculate buffer duration
                buffer_samples = len(audio_buffer) // 2  # 16-bit samples
                buffer_time = buffer_samples / self.rate

                # Process when buffer reaches threshold
                if buffer_time >= buffer_duration:
                    # Convert to numpy array
                    audio_array = np.frombuffer(audio_buffer, dtype=np.int16)
                    audio_float = audio_array.astype(np.float32) / 32768.0  # Normalize to [-1, 1]

                    # Transcribe using Whisper
                    result = self.model.transcribe(audio_float, fp16=False)
                    transcription = result["text"].strip()

                    if transcription:
                        print(f"Recognized: {transcription}")

                        # Process command if it's a robot command
                        if self.is_robot_command(transcription):
                            self.process_robot_command(transcription)

                    # Clear buffer
                    audio_buffer = b""

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error in transcription worker: {e}")
                continue

    def is_robot_command(self, text):
        """Check if recognized text contains robot commands"""
        text_lower = text.lower()
        for command in self.robot_commands:
            if command in text_lower:
                return True
        return False

    def process_robot_command(self, command_text):
        """Process recognized robot commands"""
        command_lower = command_text.lower()

        # Extract and process commands
        if "move forward" in command_lower:
            print("Robot command: Moving forward")
            self.execute_robot_command("move_forward")
        elif "move backward" in command_lower:
            print("Robot command: Moving backward")
            self.execute_robot_command("move_backward")
        elif "turn left" in command_lower:
            print("Robot command: Turning left")
            self.execute_robot_command("turn_left")
        elif "turn right" in command_lower:
            print("Robot command: Turning right")
            self.execute_robot_command("turn_right")
        elif "stop" in command_lower:
            print("Robot command: Stopping")
            self.execute_robot_command("stop")
        elif "pick up" in command_lower:
            print("Robot command: Picking up object")
            self.execute_robot_command("pick_up")
        elif "place down" in command_lower:
            print("Robot command: Placing down object")
            self.execute_robot_command("place_down")
        elif "go to" in command_lower:
            # Extract destination if available
            destination = self.extract_destination(command_text)
            if destination:
                print(f"Robot command: Going to {destination}")
                self.execute_robot_command(f"go_to_{destination}")
            else:
                print("Robot command: Going to location (destination not specified)")
                self.execute_robot_command("go_to")
        else:
            print(f"Unrecognized robot command: {command_text}")

    def extract_destination(self, command_text):
        """Extract destination from command like 'go to kitchen'"""
        # Simple keyword extraction (in practice, this would be more sophisticated)
        words = command_text.lower().split()
        for i, word in enumerate(words):
            if word == "to" and i + 1 < len(words):
                return words[i + 1]
        return None

    def execute_robot_command(self, command):
        """Execute robot command (placeholder for actual robot control)"""
        # In a real implementation, this would send commands to the robot
        print(f"Executing robot command: {command}")
        # Add actual robot control code here

def main():
    # Initialize Whisper robotic system
    whisper_system = RoboticWhisperSystem(model_size="base")

    try:
        # Start listening
        whisper_system.start_listening()

        # Keep running for 60 seconds for demonstration
        time.sleep(60)

    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        whisper_system.stop_listening()

if __name__ == "__main__":
    main()
```

### Whisper Optimization for Robotics

```
# Example: Optimized Whisper pipeline for robotics
import whisper
import torch
import numpy as np
from transformers import pipeline
import webrtcvad  # Voice Activity Detection

class OptimizedWhisperRobotics:
    def __init__(self, model_size="small"):
        # Load model with optimizations
        self.model = whisper.load_model(model_size, device="cuda" if torch.cuda.is_available() else "cpu")

        # Initialize Voice Activity Detection
        self.vad = webrtcvad.Vad()
        self.vad.set_mode(1)  # Aggressiveness mode (0-3)

        # Audio parameters
        self.sample_rate = 16000
        self.frame_duration = 30  # ms
        self.frame_size = int(self.sample_rate * self.frame_duration / 1000)

        # Command cache for faster recognition of common commands
        self.command_cache = {}

        # Initialize text classification for command parsing
        self.command_classifier = pipeline(
            "text-classification",
            model="microsoft/DialoGPT-medium",  # Placeholder - in practice, use a custom model
            device=0 if torch.cuda.is_available() else -1
        )

    def preprocess_audio(self, audio_data):
        """Preprocess audio for better Whisper performance"""
        # Convert to float32 and normalize
        if audio_data.dtype == np.int16:
            audio_data = audio_data.astype(np.float32) / 32768.0

        # Apply noise reduction (simplified)
        # In practice, use more sophisticated noise reduction algorithms
        audio_data = self.apply_noise_reduction(audio_data)

        return audio_data

    def apply_noise_reduction(self, audio_data):
        """Apply basic noise reduction"""
        # Simple spectral subtraction (in practice, use libraries like noisereduce)
        # This is a placeholder implementation
        return audio_data

    def detect_speech_activity(self, audio_frame):
        """Detect if speech is present in audio frame"""
        # Convert to 16-bit for VAD
        frame_int16 = (audio_frame * 32767).astype(np.int16)

        # VAD requires specific frame sizes (typically 10, 20, or 30ms)
        return self.vad.is_speech(frame_int16.tobytes(), self.sample_rate)

    def transcribe_with_context(self, audio_data, context_prompt=""):
        """Transcribe audio with optional context prompt"""
        # Preprocess audio
        processed_audio = self.preprocess_audio(audio_data)

        # Add context if provided
        if context_prompt:
            # In Whisper, context can be provided through the initial prompt
            result = self.model.transcribe(
                processed_audio,
                initial_prompt=context_prompt,
                fp16=torch.cuda.is_available()
            )
        else:
            result = self.model.transcribe(processed_audio, fp16=torch.cuda.is_available())

        return result

    def classify_robot_command(self, text):
        """Classify recognized text as robot command"""
        # In practice, this would use a custom trained classifier
        # For demonstration, we'll use simple keyword matching
        robot_keywords = [
            "move", "go", "turn", "stop", "pick", "place", "grasp",
            "navigate", "come", "follow", "wait", "help"
        ]

        text_lower = text.lower()
        for keyword in robot_keywords:
            if keyword in text_lower:
                return True, f"command_{keyword.replace(' ', '_')}"

        return False, "not_robot_command"

    def process_speech_command(self, audio_data, context=None):
        """Complete pipeline for processing speech commands"""
        # Transcribe audio
        result = self.transcribe_with_context(
            audio_data,
            context_prompt=context if context else "Robot command:"
        )

        recognized_text = result["text"].strip()

        # Classify as robot command
        is_robot_cmd, cmd_type = self.classify_robot_command(recognized_text)

        if is_robot_cmd:
            return {
                "text": recognized_text,
                "command_type": cmd_type,
                "confidence": result.get("avg_logprob", 0),
                "is_robot_command": True
            }
        else:
            return {
                "text": recognized_text,
                "command_type": cmd_type,
                "confidence": result.get("avg_logprob", 0),
                "is_robot_command": False
            }

# Example usage for continuous processing
def continuous_speech_processing():
    """Example of continuous speech processing for robotics"""
    robot_whisper = OptimizedWhisperRobotics(model_size="small")

    # Simulate continuous audio processing
    # In practice, this would connect to a microphone stream
    print("Starting continuous speech processing for robotics...")

    # Example context for robot commands
    context_prompt = "Robot navigation and manipulation commands: move forward, turn left, pick up object, go to location"

    # Simulate processing audio chunks
    # (In practice, replace with actual audio stream)
    for i in range(10):  # Simulate 10 audio chunks
        # Simulate audio data (in practice, capture from microphone)
        sample_audio = np.random.randn(16000 * 3).astype(np.float32)  # 3 seconds of random audio

        try:
            result = robot_whisper.process_speech_command(sample_audio, context_prompt)
            print(f"Chunk {i+1}: {result}")
        except Exception as e:
            print(f"Error processing chunk {i+1}: {e}")

        # Simulate real-time processing
        time.sleep(0.1)

if __name__ == "__main__":
    continuous_speech_processing()
```

## System Integration Perspective

### Best Practices

- **Latency Optimization**: Minimize processing delay for interactive applications
- **Robustness**: Handle various acoustic conditions and noise sources
- **Command Recognition**: Focus on recognizing robot-specific commands
- **Error Handling**: Implement graceful handling of recognition errors
- **Privacy**: Consider privacy implications of speech processing

### Integration Strategies

- **Wake Word Detection**: Implement keyword spotting for activation
- **Multi-microphone Arrays**: Use beamforming for better audio capture
- **Edge Processing**: Consider on-device processing for privacy and latency
- **Cloud Integration**: Use cloud services for complex processing when needed
- **Fallback Systems**: Implement alternative input methods

## Diagram Placeholders

![Diagram: Whisper architecture for robotic speech recognition](./img/ch17-whisper-robotics-architecture.png)

![Diagram: Speech processing pipeline from audio capture to command execution](./img/ch17-speech-processing-pipeline.png)

## Summary

- Whisper provides robust speech recognition for robotic applications
- Real-time processing requires optimization for latency and accuracy
- Integration involves audio preprocessing, command classification, and robot control
- Considerations include noise robustness and privacy

## Exercises

1. **Implementation**: Set up Whisper for real-time speech recognition with a robot. Implement basic command recognition and execution.

2. **Design**: Design a speech recognition system for a robot that operates in a noisy environment. Consider microphone placement and noise reduction techniques.

3. **Analysis**: Compare Whisper with other ASR systems (e.g., Google Speech-to-Text, Azure Speech Services) for robotics applications. What are the trade-offs?

4. **Application**: Create a wake word detection system that activates Whisper when the robot is addressed. Implement proper audio buffering and processing.

5. **Problem-solving**: Design a system that handles speech recognition errors gracefully. How would the robot ask for clarification when it doesn't understand a command?