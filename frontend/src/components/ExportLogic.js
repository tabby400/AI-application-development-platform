import JSZip from 'jszip';

/**
 * Downloads a single file as a blob
 */
export const downloadSingleFile = (file) => {
  const blob = new Blob([file.content], { type: 'text/plain' });
  triggerDownload(blob, file.name);
};

/**
 * Bundles multiple files into a .zip and triggers download
 */
export const downloadBundle = async (selectedFilesArray, bundleName = "project-export") => {
  const zip = new JSZip();
  
  selectedFilesArray.forEach(file => {
    zip.file(file.name, file.content);
  });

  const content = await zip.generateAsync({ type: "blob" });
  triggerDownload(content, `${bundleName}.zip`);
};

/**
 * Internal helper to trigger browser download
 */
const triggerDownload = (blob, filename) => {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};

/**
 * Copies file content to system clipboard
 */
export const copyToClipboard = (content) => {
  navigator.clipboard.writeText(content);
};