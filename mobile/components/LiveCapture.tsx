import React, { useRef, useState, useEffect } from 'react';
import { View, StyleSheet, Text } from 'react-native';
import { Camera } from 'react-native-vision-camera'; // Day 12 ChromaSense pattern
// import * as tf from '@tensorflow/tfjs-react-native';
// import { bundleResourceIO } from '@tensorflow/tfjs-react-native';

export const LiveCapture: React.FC<{ athleteId: string }> = ({ athleteId }) => {
    const cameraRef = useRef<Camera>(null);
    const [isRecording, setIsRecording] = useState(false);
    const [nudgeMessage, setNudgeMessage] = useState<string | null>(null);
    const wsRef = useRef<WebSocket | null>(null);

    useEffect(() => {
        // Connect to Coach-View mirroring socket
        wsRef.current = new WebSocket(`ws://localhost:8025/api/v1/ws/capture/${athleteId}`);
        return () => wsRef.current?.close();
    }, [athleteId]);

    // Mock TFLite frame processor (runs at 30-60fps on-device)
    const frameProcessor = (frame: any) => {
        'worklet';
        // Extract 33 landmarks via INT8 Quantized model
        // const keypoints = runTFLiteModel(frame);
        const mockKeypoints = { front_knee_angle: 155.0 }; // Simulated outlier

        // Basic on-device outlier detection (no cloud latency)
        if (mockKeypoints.front_knee_angle < 160.0) {
            triggerBetweenRepNudge("Front knee collapsing. Brace harder!");
        }
    };

    const triggerBetweenRepNudge = (message: string) => {
        // Ensure we don't interrupt mid-action; usually gated by a "return-to-mark" phase detection
        setNudgeMessage(message);
        // Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy); // Day 09 GlassRoom Pattern
        
        // Mirror to Coach
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify({
                type: 'outlier_nudge',
                message: message,
                timestamp: Date.now()
            }));
        }

        setTimeout(() => setNudgeMessage(null), 2000); // Flash for 2 seconds
    };

    return (
        <View style={StyleSheet.absoluteFill}>
            {/* <Camera ref={cameraRef} frameProcessor={frameProcessor} /> */}
            <View style={styles.overlay}>
                <Text style={styles.text}>Skeleton Overlay Active</Text>
                {nudgeMessage && <Text style={styles.nudgeBox}>{nudgeMessage}</Text>}
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    overlay: { position: 'absolute', top: 50, left: 20 },
    text: { color: 'green', fontSize: 18, fontWeight: 'bold' },
    nudgeBox: { marginTop: 20, backgroundColor: 'red', color: 'white', padding: 10, fontSize: 16 }
});
