/**
 * Hands a file the server made to the window, which asks where to save it.
 *
 * @param {{ file_name: string, media_type: string, data: string }} file `data` is base64.
 */
export function saveFile({ file_name, media_type, data }) {
  const bytes = Uint8Array.from(atob(data), (each) => each.charCodeAt(0));
  const url = URL.createObjectURL(new Blob([bytes], { type: media_type }));
  const link = document.createElement('a');
  link.href = url;
  link.download = file_name;
  link.click();
  // Freed only after the download has had the chance to start.
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
