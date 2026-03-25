const API_BASE_URL = window.location.origin;
const RECONNECT_DELAY_MS = 5000;
const recorder = new AudioRecorder();

// Audio context and buffers
let audioContext = null;
let audioBuffers = [];
let pendingAudioPaths = new Set();
let currentAudioPath = null;
let ws = null;
let reconnectTimer = null;

// DOM Elements
const runtimeStatus = document.getElementById('runtimeStatus');
const readinessDetails = document.getElementById('readinessDetails');
const refreshReadinessBtn = document.getElementById('refreshReadiness');
const startRecordingBtn = document.getElementById('startRecording');
const stopRecordingBtn = document.getElementById('stopRecording');
const transcriptionArea = document.getElementById('transcription');
const asrStatus = document.getElementById('asrStatus');
const ttsInput = document.getElementById('ttsInput');
const generateSpeechBtn = document.getElementById('generateSpeech');
const ttsStatus = document.getElementById('ttsStatus');
const audioPlayer = document.getElementById('audioPlayer');
const downloadAudioBtn = document.getElementById('downloadAudio');
const audioFileInput = document.getElementById('audioFileInput');
const uploadAudioBtn = document.getElementById('uploadAudio');

const STATUS_META = {
    loading: {
        label: 'loading',
        className: 'status loading'
    },
    ready: {
        label: 'ready',
        className: 'status success'
    },
    no_speech_detected: {
        label: 'no speech detected',
        className: 'status warning'
    },
    error: {
        label: 'error',
        className: 'status error'
    },
    reconnecting: {
        label: 'reconnecting',
        className: 'status warning'
    }
};

function setStatus(element, state, message, actionHint = '') {
    const meta = STATUS_META[state] || STATUS_META.error;
    const details = actionHint ? ` Action: ${actionHint}` : '';
    element.textContent = `[${meta.label}] ${message}${details}`;
    element.className = meta.className;
    element.dataset.state = state;
}

function getReadinessItemClass(status) {
    if (status === 'ready') {
        return 'ready';
    }
    if (status === 'degraded' || status === 'disabled') {
        return 'degraded';
    }
    if (status === 'failed') {
        return 'failed';
    }
    return '';
}

function addReadinessDetail(label, value, status = '') {
    const item = document.createElement('li');
    item.textContent = `${label}: ${value}`;
    const itemClass = getReadinessItemClass(status);
    if (itemClass) {
        item.classList.add(itemClass);
    }
    readinessDetails.appendChild(item);
}

function clearReadinessDetails() {
    readinessDetails.innerHTML = '';
}

async function fetchJson(url) {
    const response = await fetch(url);
    let payload = {};

    try {
        payload = await response.json();
    } catch (_error) {
        payload = {};
    }

    if (!response.ok) {
        throw new Error(payload.error || `Request failed (${response.status})`);
    }

    return payload;
}

function renderReadinessSnapshot(readinessPayload = {}, healthPayload = {}) {
    clearReadinessDetails();

    const runtime = readinessPayload.runtime || healthPayload.runtime || {};
    const runtimeStatusValue = runtime.runtime_status || 'unknown';
    const runtimeStatusSummary = runtimeStatusValue.replace(/_/g, ' ');
    const degradedReasons = runtime.degraded_reasons || [];
    const artifacts = readinessPayload.artifacts || {};

    if (runtimeStatusValue === 'ready') {
        setStatus(
            runtimeStatus,
            'ready',
            'Backend runtime and web tool artifacts are ready.'
        );
    } else if (runtimeStatusValue === 'degraded') {
        setStatus(
            runtimeStatus,
            'reconnecting',
            'Runtime is degraded; some features may fail.',
            'Review readiness details and resolve degraded components before production checks.'
        );
    } else if (runtimeStatusValue === 'failed') {
        setStatus(
            runtimeStatus,
            'error',
            'Runtime is not ready due to critical failures.',
            'Resolve failed components, then refresh readiness.'
        );
    } else {
        setStatus(
            runtimeStatus,
            'loading',
            `Runtime status is "${runtimeStatusSummary}".`,
            'Wait for startup completion and refresh readiness.'
        );
    }

    addReadinessDetail('Runtime status', runtimeStatusSummary, runtimeStatusValue);
    addReadinessDetail(
        'Readiness route',
        readinessPayload.ready ? 'ready' : 'not ready',
        readinessPayload.ready ? 'ready' : 'degraded'
    );

    if (runtime.last_health_update) {
        addReadinessDetail('Last health update', runtime.last_health_update, 'ready');
    }

    const artifactEntries = Object.entries(artifacts);
    if (artifactEntries.length === 0) {
        addReadinessDetail(
            'Frontend artifacts',
            'No artifact checks reported',
            'degraded'
        );
    }

    for (const [artifactName, artifactState] of artifactEntries) {
        const exists = artifactState.exists ? 'available' : 'missing';
        const artifactStatus = artifactState.exists ? 'ready' : 'failed';
        addReadinessDetail(
            `Artifact ${artifactName}`,
            `${exists} (${artifactState.path})`,
            artifactStatus
        );
    }

    if (degradedReasons.length > 0) {
        addReadinessDetail('Runtime warnings', degradedReasons.join(' | '), 'degraded');
    }
}

function renderReadinessError(error) {
    clearReadinessDetails();
    addReadinessDetail('Readiness error', error.message, 'failed');
}

async function loadRuntimeReadiness() {
    setStatus(
        runtimeStatus,
        'loading',
        'Fetching backend readiness from /health and /readiness...'
    );

    try {
        const [healthPayload, readinessPayload] = await Promise.all([
            fetchJson(`${API_BASE_URL}/health`),
            fetchJson(`${API_BASE_URL}/readiness`)
        ]);

        renderReadinessSnapshot(readinessPayload, healthPayload);
    } catch (error) {
        setStatus(
            runtimeStatus,
            'error',
            'Unable to load readiness snapshot.',
            'Confirm backend is running, then click Refresh Readiness.'
        );
        renderReadinessError(error);
    }
}

async function ensureAudioContext() {
    if (!audioContext) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
    } else if (audioContext.state === 'suspended') {
        await audioContext.resume();
    }

    return audioContext;
}

function cleanupCurrentAudioPath() {
    if (currentAudioPath) {
        URL.revokeObjectURL(currentAudioPath);
        currentAudioPath = null;
    }
}

function resetTtsBuffers() {
    audioBuffers = [];
    pendingAudioPaths.clear();
}

function scheduleReconnect() {
    if (reconnectTimer !== null) {
        return;
    }

    reconnectTimer = window.setTimeout(() => {
        reconnectTimer = null;
        connectWebSocket();
    }, RECONNECT_DELAY_MS);
}

async function submitAudioForAsr(audioBlob) {
    const formData = new FormData();
    formData.append('file', audioBlob, 'recording.wav');

    const response = await fetch(`${API_BASE_URL}/asr`, {
        method: 'POST',
        body: formData
    });

    let payload = {};
    try {
        payload = await response.json();
    } catch (_error) {
        payload = {};
    }

    if (!response.ok) {
        throw new Error(payload.error || `ASR request failed (${response.status})`);
    }

    const text = typeof payload.text === 'string' ? payload.text : '';
    transcriptionArea.value = text;

    if (payload.status === 'no_speech_detected' || text.trim() === '') {
        setStatus(
            asrStatus,
            'no_speech_detected',
            'No speech detected in the submitted audio.',
            'Try speaking louder, reduce background noise, or record a longer sample.'
        );
        return;
    }

    setStatus(asrStatus, 'ready', 'Transcription complete.');
}

// File upload handler with format conversion
uploadAudioBtn.addEventListener('click', async () => {
    const file = audioFileInput.files[0];
    if (!file) {
        setStatus(
            asrStatus,
            'error',
            'No audio file selected.',
            'Choose an audio file and retry upload.'
        );
        return;
    }

    let uploadAudioContext = null;

    try {
        setStatus(asrStatus, 'loading', 'Processing uploaded audio for ASR...');

        uploadAudioContext = new (window.AudioContext || window.webkitAudioContext)();
        const arrayBuffer = await file.arrayBuffer();
        const audioBuffer = await uploadAudioContext.decodeAudioData(arrayBuffer);

        const wavBuffer = await audioBufferToWav(audioBuffer);
        const wavBlob = new Blob([wavBuffer], { type: 'audio/wav' });

        await submitAudioForAsr(wavBlob);
    } catch (error) {
        setStatus(
            asrStatus,
            'error',
            `ASR upload failed: ${error.message}`,
            'Verify backend readiness and microphone format requirements, then retry.'
        );
    } finally {
        if (uploadAudioContext) {
            uploadAudioContext.close();
        }
    }
});

// Recording handlers
startRecordingBtn.addEventListener('click', async () => {
    try {
        setStatus(asrStatus, 'loading', 'Requesting microphone access...');
        await recorder.start();
        startRecordingBtn.disabled = true;
        stopRecordingBtn.disabled = false;
        setStatus(
            asrStatus,
            'loading',
            'Recording in progress.',
            'Click Stop Recording when you finish speaking.'
        );
    } catch (error) {
        setStatus(
            asrStatus,
            'error',
            `Unable to start recording: ${error.message}`,
            'Check browser microphone permissions and retry.'
        );
    }
});

stopRecordingBtn.addEventListener('click', async () => {
    try {
        setStatus(asrStatus, 'loading', 'Stopping recording and submitting to ASR...');
        const audioBlob = await recorder.stop();
        startRecordingBtn.disabled = false;
        stopRecordingBtn.disabled = true;

        await submitAudioForAsr(audioBlob);
    } catch (error) {
        setStatus(
            asrStatus,
            'error',
            `ASR processing failed: ${error.message}`,
            'Retry recording after refreshing readiness state.'
        );
        startRecordingBtn.disabled = false;
        stopRecordingBtn.disabled = true;
    }
});

function connectWebSocket() {
    const wsProtocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    setStatus(ttsStatus, 'loading', 'Connecting to TTS websocket...');

    ws = new WebSocket(`${wsProtocol}://${window.location.host}/tts-ws`);

    ws.onopen = async () => {
        generateSpeechBtn.disabled = false;
        setStatus(ttsStatus, 'ready', 'Connected to TTS service.');

        try {
            await ensureAudioContext();
        } catch (error) {
            setStatus(
                ttsStatus,
                'error',
                `Audio context initialization failed: ${error.message}`,
                'Interact with the page to unlock browser audio and retry.'
            );
        }
    };

    ws.onmessage = async (event) => {
        let response = {};
        try {
            response = JSON.parse(event.data);
        } catch (_error) {
            setStatus(
                ttsStatus,
                'error',
                'Invalid TTS websocket payload received.',
                'Retry generation after websocket reconnects.'
            );
            return;
        }

        if (response.status === 'partial') {
            setStatus(ttsStatus, 'loading', 'Generating and buffering TTS audio...');

            try {
                const rawAudioPath = typeof response.audioPath === 'string' ? response.audioPath : '';
                const audioPath = rawAudioPath.split('/').pop();

                if (!audioPath) {
                    throw new Error('Missing audio path in websocket payload');
                }

                pendingAudioPaths.add(audioPath);
                const ctx = await ensureAudioContext();

                const audioResponse = await fetchWithRetry(`${API_BASE_URL}/cache/${audioPath}`);
                const arrayBuffer = await audioResponse.arrayBuffer();

                if (arrayBuffer.byteLength === 0) {
                    throw new Error('Empty audio data received for partial chunk');
                }

                const decodedBuffer = await ctx.decodeAudioData(arrayBuffer);
                audioBuffers.push(decodedBuffer);
                pendingAudioPaths.delete(audioPath);
            } catch (error) {
                setStatus(
                    ttsStatus,
                    'error',
                    `Error loading partial TTS chunk: ${error.message}`,
                    'Wait for reconnect and generate speech again.'
                );
                resetTtsBuffers();
            }
        } else if (response.status === 'complete') {
            if (pendingAudioPaths.size > 0) {
                setStatus(ttsStatus, 'loading', 'Finalizing pending TTS chunks...');
                await new Promise((resolve) => setTimeout(resolve, 500));
            }

            if (audioBuffers.length === 0) {
                setStatus(
                    ttsStatus,
                    'error',
                    'TTS completed without audio output.',
                    'Retry generation and verify backend logs if this repeats.'
                );
                resetTtsBuffers();
                return;
            }

            try {
                const ctx = await ensureAudioContext();
                const targetSampleRate = 16000;
                const totalLength = audioBuffers.reduce((acc, buffer) => {
                    const ratio = targetSampleRate / buffer.sampleRate;
                    return acc + Math.ceil(buffer.length * ratio);
                }, 0);

                const combinedBuffer = ctx.createBuffer(1, totalLength, targetSampleRate);

                let offset = 0;
                for (const buffer of audioBuffers) {
                    let channelData = buffer.getChannelData(0);
                    if (buffer.sampleRate !== targetSampleRate) {
                        channelData = await resampleAudio(channelData, buffer.sampleRate, targetSampleRate);
                    }
                    combinedBuffer.copyToChannel(channelData, 0, offset);
                    offset += channelData.length;
                }

                const wavBlob = new Blob([await audioBufferToWav(combinedBuffer)], { type: 'audio/wav' });
                cleanupCurrentAudioPath();
                const audioUrl = URL.createObjectURL(wavBlob);

                audioPlayer.src = audioUrl;
                audioPlayer.load();
                downloadAudioBtn.disabled = false;
                currentAudioPath = audioUrl;

                setStatus(ttsStatus, 'ready', 'Audio generated successfully.');
            } catch (error) {
                setStatus(
                    ttsStatus,
                    'error',
                    `Error combining TTS audio: ${error.message}`,
                    'Retry generation after checking readiness state.'
                );
            } finally {
                resetTtsBuffers();
            }
        } else if (response.status === 'error') {
            setStatus(
                ttsStatus,
                'error',
                `TTS service error: ${response.message || 'unknown error'}`,
                'Retry once websocket status returns to ready.'
            );
            resetTtsBuffers();
        }
    };

    ws.onclose = () => {
        generateSpeechBtn.disabled = true;
        setStatus(
            ttsStatus,
            'reconnecting',
            `TTS websocket disconnected. Reconnecting in ${RECONNECT_DELAY_MS / 1000} seconds...`,
            'Wait for automatic retry or click Generate Speech to reconnect immediately.'
        );

        resetTtsBuffers();
        cleanupCurrentAudioPath();
        scheduleReconnect();
    };

    ws.onerror = () => {
        setStatus(
            ttsStatus,
            'reconnecting',
            'TTS websocket error detected. Automatic reconnect is in progress.',
            'If this persists, confirm /health and /readiness are reachable.'
        );

        resetTtsBuffers();
        cleanupCurrentAudioPath();
    };
}

// Convert AudioBuffer to WAV with specific format requirements
async function audioBufferToWav(buffer) {
    // Resample to 16kHz if needed
    let audioData = buffer.getChannelData(0);
    if (buffer.sampleRate !== 16000) {
        audioData = await resampleAudio(audioData, buffer.sampleRate, 16000);
    }

    const numChannels = 1; // Mono
    const sampleRate = 16000;
    const format = 1; // PCM
    const bitDepth = 16;

    const dataLength = audioData.length * (bitDepth / 8);
    const headerLength = 44;
    const totalLength = headerLength + dataLength;

    const arrayBuffer = new ArrayBuffer(totalLength);
    const view = new DataView(arrayBuffer);

    // Write WAV header
    writeString(view, 0, 'RIFF');
    view.setUint32(4, totalLength - 8, true);
    writeString(view, 8, 'WAVE');
    writeString(view, 12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, format, true);
    view.setUint16(22, numChannels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * numChannels * (bitDepth / 8), true);
    view.setUint16(32, numChannels * (bitDepth / 8), true);
    view.setUint16(34, bitDepth, true);
    writeString(view, 36, 'data');
    view.setUint32(40, dataLength, true);

    // Write audio data
    floatTo16BitPCM(view, 44, audioData);

    return arrayBuffer;
}

function resampleAudio(audioData, originalSampleRate, targetSampleRate) {
    const ratio = targetSampleRate / originalSampleRate;
    const newLength = Math.round(audioData.length * ratio);
    const result = new Float32Array(newLength);

    for (let i = 0; i < newLength; i++) {
        const position = i / ratio;
        const index = Math.floor(position);
        const fraction = position - index;

        if (index + 1 < audioData.length) {
            result[i] = audioData[index] * (1 - fraction) + audioData[index + 1] * fraction;
        } else {
            result[i] = audioData[index];
        }
    }

    return result;
}

function writeString(view, offset, string) {
    for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
    }
}

function floatTo16BitPCM(view, offset, input) {
    for (let i = 0; i < input.length; i++, offset += 2) {
        const s = Math.max(-1, Math.min(1, input[i]));
        view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
    }
}

generateSpeechBtn.addEventListener('click', () => {
    const text = ttsInput.value.trim();
    if (!text) {
        setStatus(
            ttsStatus,
            'error',
            'No text provided for TTS.',
            'Enter text before generating speech.'
        );
        return;
    }

    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ text }));
        setStatus(ttsStatus, 'loading', 'Generating TTS audio...');
    } else {
        setStatus(
            ttsStatus,
            'reconnecting',
            'TTS websocket is disconnected.',
            'Reconnecting now. Retry generation when status is ready.'
        );
        connectWebSocket();
    }
});

downloadAudioBtn.addEventListener('click', () => {
    if (currentAudioPath) {
        const link = document.createElement('a');
        link.href = currentAudioPath;
        link.download = `combined_audio_${Date.now()}.wav`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
});

refreshReadinessBtn.addEventListener('click', () => {
    loadRuntimeReadiness();
});

// Clean up resources when leaving the page
window.addEventListener('beforeunload', () => {
    if (reconnectTimer !== null) {
        window.clearTimeout(reconnectTimer);
    }

    if (audioContext) {
        audioContext.close();
    }

    if (ws) {
        ws.close();
    }

    cleanupCurrentAudioPath();
    resetTtsBuffers();
});

// Initialize readiness and WebSocket connection
loadRuntimeReadiness();
connectWebSocket();

async function fetchWithRetry(url, maxRetries = 3, retryDelay = 1000) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response;
        } catch (error) {
            if (i === maxRetries - 1) {
                throw error;
            }
            await new Promise((resolve) => setTimeout(resolve, retryDelay));
        }
    }
}
