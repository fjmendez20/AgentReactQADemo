import { ContentBlock } from "@langchain/core/messages";
import { toast } from "sonner";

// Tipos que el backend puede leer como Historia de Usuario.
export const TEXT_FILE_TYPES = ["text/plain", "text/markdown"] as const;

/**
 * Devuelve el MIME real del archivo. Algunos navegadores/SO entregan file.type
 * vacío para .md, así que usamos la extensión como respaldo.
 */
export function getFileMimeType(file: File): string {
  if (TEXT_FILE_TYPES.includes(file.type as (typeof TEXT_FILE_TYPES)[number])) {
    return file.type;
  }

  const extension = file.name.toLowerCase().split(".").pop();
  if (extension === "md" || extension === "markdown") return "text/markdown";
  if (extension === "txt") return "text/plain";
  return file.type;
}

/**
 * Convierte un archivo en un bloque multimodal compatible con el backend.
 * Solo se envían archivos de texto; el contenido viaja en base64.
 */
export async function fileToContentBlock(
  file: File,
): Promise<ContentBlock.Multimodal.Data> {
  const mimeType = getFileMimeType(file);
  if (!TEXT_FILE_TYPES.includes(mimeType as (typeof TEXT_FILE_TYPES)[number])) {
    toast.error(
      `Unsupported file type: ${file.type || file.name}. Upload a .md or .txt file.`,
    );
    return Promise.reject(new Error(`Unsupported file type: ${file.type}`));
  }

  return {
    type: "file",
    mimeType,
    data: await fileToBase64(file),
    metadata: { filename: file.name },
  };
}

/** Lee el archivo como base64 y quita el prefijo `data:...;base64,`. */
export async function fileToBase64(file: File): Promise<string> {
  return new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const result = reader.result as string;
      resolve(result.split(",")[1]);
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

/** Type guard para reconocer los bloques de archivo que envía esta UI. */
export function isBase64ContentBlock(
  block: unknown,
): block is ContentBlock.Multimodal.Data {
  if (typeof block !== "object" || block === null || !("type" in block))
    return false;
  return (
    (block as { type: unknown }).type === "file" &&
    "mimeType" in block &&
    TEXT_FILE_TYPES.includes(
      (block as { mimeType: string })
        .mimeType as (typeof TEXT_FILE_TYPES)[number],
    )
  );
}
