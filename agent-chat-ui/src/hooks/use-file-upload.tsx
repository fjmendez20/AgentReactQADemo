import { useState, useRef, useEffect, useCallback, ChangeEvent } from "react";
import { toast } from "sonner";
import { ContentBlock } from "@langchain/core/messages";
import {
  fileToContentBlock,
  getFileMimeType,
  TEXT_FILE_TYPES,
} from "@/lib/multimodal-utils";

// La UI solo acepta los mismos tipos que el backend puede interpretar como HU.
export const SUPPORTED_FILE_TYPES = [...TEXT_FILE_TYPES];

interface UseFileUploadOptions {
  initialBlocks?: ContentBlock.Multimodal.Data[];
}

/** Valida el archivo por MIME o por extensión (.md/.txt). */
function isValidFile(file: File): boolean {
  return TEXT_FILE_TYPES.includes(
    getFileMimeType(file) as (typeof TEXT_FILE_TYPES)[number],
  );
}

/** Evita subir dos veces el mismo archivo en el mismo mensaje. */
function isDuplicateFile(
  file: File,
  blocks: ContentBlock.Multimodal.Data[],
): boolean {
  const mimeType = getFileMimeType(file);
  return blocks.some(
    (block) =>
      block.type === "file" &&
      block.mimeType === mimeType &&
      block.metadata?.filename === file.name,
  );
}

export function useFileUpload({
  initialBlocks = [],
}: UseFileUploadOptions = {}) {
  const [contentBlocks, setContentBlocks] =
    useState<ContentBlock.Multimodal.Data[]>(initialBlocks);
  const dropRef = useRef<HTMLDivElement>(null);
  const [dragOver, setDragOver] = useState(false);
  const dragCounter = useRef(0);

  // Procesa archivos del input, drag & drop o portapapeles.
  const addFiles = useCallback(
    async (files: File[]) => {
      const validFiles = files.filter(isValidFile);
      const duplicateFiles = validFiles.filter((file) =>
        isDuplicateFile(file, contentBlocks),
      );
      const uniqueFiles = validFiles.filter(
        (file) => !isDuplicateFile(file, contentBlocks),
      );

      if (validFiles.length !== files.length) {
        toast.error("Upload a TXT or MD file.");
      }
      if (duplicateFiles.length > 0) {
        toast.error(
          `Duplicate file(s) detected: ${duplicateFiles.map((file) => file.name).join(", ")}.`,
        );
      }

      if (uniqueFiles.length > 0) {
        const newBlocks = await Promise.all(
          uniqueFiles.map(fileToContentBlock),
        );
        setContentBlocks((prev) => [...prev, ...newBlocks]);
      }
    },
    [contentBlocks],
  );

  const handleFileUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    if (event.target.files) {
      await addFiles(Array.from(event.target.files));
    }
    event.target.value = "";
  };

  useEffect(() => {
    if (!dropRef.current) return;

    const handleWindowDragEnter = (event: DragEvent) => {
      if (event.dataTransfer?.types?.includes("Files")) {
        dragCounter.current += 1;
        setDragOver(true);
      }
    };
    const handleWindowDragLeave = (event: DragEvent) => {
      if (event.dataTransfer?.types?.includes("Files")) {
        dragCounter.current -= 1;
        if (dragCounter.current <= 0) {
          setDragOver(false);
          dragCounter.current = 0;
        }
      }
    };
    const handleWindowDrop = async (event: DragEvent) => {
      event.preventDefault();
      event.stopPropagation();
      dragCounter.current = 0;
      setDragOver(false);
      if (event.dataTransfer) {
        await addFiles(Array.from(event.dataTransfer.files));
      }
    };
    const handleWindowDragEnd = () => {
      dragCounter.current = 0;
      setDragOver(false);
    };
    const handleWindowDragOver = (event: DragEvent) => {
      event.preventDefault();
      event.stopPropagation();
    };

    const handleDragOver = (event: DragEvent) => {
      event.preventDefault();
      event.stopPropagation();
      setDragOver(true);
    };
    const handleDragEnter = (event: DragEvent) => {
      event.preventDefault();
      event.stopPropagation();
      setDragOver(true);
    };
    const handleDragLeave = (event: DragEvent) => {
      event.preventDefault();
      event.stopPropagation();
      setDragOver(false);
    };

    const element = dropRef.current;
    element.addEventListener("dragover", handleDragOver);
    element.addEventListener("dragenter", handleDragEnter);
    element.addEventListener("dragleave", handleDragLeave);
    window.addEventListener("dragenter", handleWindowDragEnter);
    window.addEventListener("dragleave", handleWindowDragLeave);
    window.addEventListener("drop", handleWindowDrop);
    window.addEventListener("dragend", handleWindowDragEnd);
    window.addEventListener("dragover", handleWindowDragOver);

    return () => {
      element.removeEventListener("dragover", handleDragOver);
      element.removeEventListener("dragenter", handleDragEnter);
      element.removeEventListener("dragleave", handleDragLeave);
      window.removeEventListener("dragenter", handleWindowDragEnter);
      window.removeEventListener("dragleave", handleWindowDragLeave);
      window.removeEventListener("drop", handleWindowDrop);
      window.removeEventListener("dragend", handleWindowDragEnd);
      window.removeEventListener("dragover", handleWindowDragOver);
      dragCounter.current = 0;
    };
  }, [addFiles]);

  const removeBlock = (idx: number) => {
    setContentBlocks((prev) => prev.filter((_, i) => i !== idx));
  };

  const resetBlocks = () => setContentBlocks([]);

  const handlePaste = async (
    event: React.ClipboardEvent<HTMLTextAreaElement | HTMLInputElement>,
  ) => {
    const items = event.clipboardData.items;
    if (!items) return;

    const files: File[] = [];
    for (let i = 0; i < items.length; i += 1) {
      if (items[i].kind === "file") {
        const file = items[i].getAsFile();
        if (file) files.push(file);
      }
    }

    if (files.length > 0) {
      event.preventDefault();
      await addFiles(files);
    }
  };

  return {
    contentBlocks,
    setContentBlocks,
    handleFileUpload,
    dropRef,
    removeBlock,
    resetBlocks,
    dragOver,
    handlePaste,
  };
}
