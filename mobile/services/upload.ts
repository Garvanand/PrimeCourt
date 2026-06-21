/**
 * PrimeCourt: Post-Session Upload Flow
 * Transmits the raw video to MinIO (Day 05 pattern) and triggers the heavy DTW backend pipeline.
 */

export const uploadSessionVideo = async (videoPath: string, athleteId: string) => {
    // 1. Request presigned URL from backend
    const presignedResponse = await fetch(`http://localhost:8025/api/v1/upload/presigned?athleteId=${athleteId}`);
    const { uploadUrl, fileKey } = await presignedResponse.json();

    // 2. Upload raw MP4 to MinIO (direct to bucket, bypassing backend RAM)
    const formData = new FormData();
    formData.append('file', {
        uri: videoPath,
        name: 'session.mp4',
        type: 'video/mp4'
    } as any);

    await fetch(uploadUrl, {
        method: 'PUT',
        body: formData
    });

    // 3. Trigger heavy DTW backend pipeline
    await fetch(`http://localhost:8025/api/v1/pipeline/trigger`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fileKey, athleteId })
    });
    
    return true;
};
