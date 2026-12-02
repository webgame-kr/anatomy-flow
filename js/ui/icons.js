// UI 개편 V3 선 아이콘(24 viewBox, 선 1.6, 끝 둥글게). 경로는 디자인 캔버스 V3 시안에서 그대로 옮겼다.
// 사용: icon('home') → <svg class="ui-ic"> 문자열. 꾸밈용이므로 aria-hidden. 버튼에 글자가 없으면 버튼에 aria-label을 단다.
export const ICONS = {
 "search": "<circle cx=\"11\" cy=\"11\" r=\"6\"/><path d=\"M16 16l4 4\"/>",
 "home": "<path d=\"M4 11l8-7 8 7v9H4z\"/>",
 "atlas": "<circle cx=\"12\" cy=\"5.5\" r=\"2.5\"/><path d=\"M12 8v7m-5-4h10M12 15l-3 6m3-6l3 6\"/>",
 "library": "<path d=\"M4 5h6v14H4zM14 5h6v14h-6z\"/>",
 "quiz": "<path d=\"M5 4h14v16H5z\"/><path d=\"M9.5 9.2a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.6v.1\"/>",
 "wrong": "<path d=\"M6 4h9l4 4v12H6z\"/><path d=\"M10 12l4 4m0-4l-4 4\"/>",
 "records": "<path d=\"M5 20V11m7 9V5m7 15v-6\"/>",
 "settings": "<circle cx=\"12\" cy=\"12\" r=\"3\"/><path d=\"M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6l2.1 2.1m0-12.8l-2.1 2.1M7.7 16.3l-2.1 2.1\"/>",
 "rotate": "<path d=\"M20 12a8 8 0 1 1-2.3-5.6M20 4v4h-4\"/>",
 "pan": "<path d=\"M12 3v18M3 12h18M12 3l-3 3m3-3l3 3M12 21l-3-3m3 3l3-3M3 12l3-3m-3 3l3 3M21 12l-3-3m3 3l-3 3\"/>",
 "zoomIn": "<circle cx=\"11\" cy=\"11\" r=\"6\"/><path d=\"M16 16l4 4M8.5 11h5M11 8.5v5\"/>",
 "zoomOut": "<circle cx=\"11\" cy=\"11\" r=\"6\"/><path d=\"M16 16l4 4M8.5 11h5\"/>",
 "view": "<path d=\"M12 3l8 4.5v9L12 21l-8-4.5v-9z\"/><path d=\"M4 7.5l8 4.5 8-4.5M12 12v9\"/>",
 "isolate": "<path d=\"M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5\"/><rect x=\"9\" y=\"9\" width=\"6\" height=\"6\"/>",
 "hide": "<path d=\"M4 4l16 16M9.9 6A9.8 9.8 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a16 16 0 0 1-2.8 3.6M6.4 7.6A15.6 15.6 0 0 0 2.5 12s3.5 6.5 9.5 6.5c1.4 0 2.7-.3 3.8-.8\"/>",
 "reset": "<path d=\"M4 12a8 8 0 1 0 2.3-5.6M4 4v4h4\"/>",
 "more": "<path d=\"M6 12h.01M12 12h.01M18 12h.01\"/>",
 "back": "<path d=\"M19 12H5M11 6l-6 6 6 6\"/>",
 "star": "<path d=\"M12 4l2.4 5 5.4.6-4 3.7 1.1 5.3L12 16l-4.9 2.6 1.1-5.3-4-3.7 5.4-.6z\"/>",
 "label": "<path d=\"M4 4h8l8 8-8 8-8-8z\"/><circle cx=\"9\" cy=\"9\" r=\"1.4\"/>",
 "chevronRight": "<path d=\"M9 6l6 6-6 6\"/>",
 "chevronDown": "<path d=\"M6 9l6 6 6-6\"/>",
 "bulb": "<path d=\"M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z\"/>",
 "eye": "<path d=\"M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z\"/><circle cx=\"12\" cy=\"12\" r=\"2.8\"/>",
 "arrowRight": "<path d=\"M5 12h14M13 6l6 6-6 6\"/>",
 "list": "<path d=\"M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01\"/>",
 "pause": "<path d=\"M9 5v14M15 5v14\"/>",
 "info": "<circle cx=\"12\" cy=\"12\" r=\"8.5\"/><path d=\"M12 11v5.5M12 7.8v.1\"/>",
 "alert": "<path d=\"M12 7v6M12 16.5v.1\"/>",
 "down": "<path d=\"M12 5v14M6 13l6 6 6-6\"/>",
 "close": "<path d=\"M6 6l12 12M18 6L6 18\"/>",
 "check": "<path d=\"M5 12.5l4.5 4.5L19 7.5\"/>",
 "filter": "<path d=\"M4 6h16M7 12h10M10 18h4\"/>",
 "download": "<path d=\"M12 4v11M7 10l5 5 5-5M5 20h14\"/>",
 "play": "<path d=\"M8 5.5v13l10-6.5z\"/>"
};
export function icon(name, cls = '') {
  const d = ICONS[name];
  if (!d) return '';
  return `<svg class="ui-ic${cls ? ' ' + cls : ''}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${d}</svg>`;
}
