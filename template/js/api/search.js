import { ENDPOINTS } from './endpoints.js';
import { httpGet, httpPost } from './client.js';

/**
 * Load real keyframe metadata from file
 */
export async function loadMetadata() {
  try {
    console.log('🔍 Loading real keyframe metadata...');
    const response = await fetch('/data/metadata/path_keyframe.json');
    const metadata = await response.json();

    return metadata;
  } catch (error) {
    console.error('❌ Error loading real keyframe metadata:', error);
    return {};
  }
}

/**
 * Load real scene metadata from file
 */
export async function loadSceneMetadata() {
  try {
    console.log('🔍 Loading real scene metadata...');
    const response = await fetch('/data/metadata/path_scene.json');
    const metadata = await response.json();
    return metadata;
  } catch (error) {
    console.error('❌ Error loading real scene metadata:', error);
    return {};
  }
}

export async function searchApi(payload) {
  // payload giữ schema bạn đã dùng trong callBackend cũ
  return httpPost(ENDPOINTS.search, payload);
}

// Cached loader for local video URLs by folder (e.g., L01_V001)
const indexLinkCache = new Map();
const LOCAL_VIDEO_BASE = '/data/video/video';

/**
 * Build local MP4 URL for a given folder (e.g., L01_V001 -> /data/video/video/L01_V001.mp4)
 * Caches results per folder.
 */
export async function getWatchUrlForFolder(folderName) {
  if (!folderName) return null;
  if (indexLinkCache.has(folderName)) {
    return indexLinkCache.get(folderName);
  }

  const safeFolder = encodeURIComponent(folderName);
  const localUrl = `${LOCAL_VIDEO_BASE}/${safeFolder}.mp4`;
  indexLinkCache.set(folderName, localUrl);
  return localUrl;
}

/**
 * Load FPS mapping per video (folder): { "L01_V001": 25.0, ... }
 */
export async function loadFpsMapping() {
  try {
    console.log('🔍 Loading FPS mapping...');
    const response = await fetch('/data/metadata/fps_mapping.json');
    if (!response.ok) return {};
    const mapping = await response.json();
    return mapping || {};
  } catch (err) {
    console.error('❌ Error loading FPS mapping:', err);
    return {};
  }
}