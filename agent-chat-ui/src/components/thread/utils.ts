import type { Message } from "@langchain/langgraph-sdk";

/**
 * Extracts a string summary from a message's content, supporting multimodal (text, image, file, etc.).
 * - If text is present, returns the joined text.
 * - If not, returns a label for the first non-text modality (e.g., 'Image', 'Other').
 * - If unknown, returns 'Multimodal message'.
 */
export function getContentString(content: Message["content"]): string {
  if (typeof content === "string") return content;
  const texts = content
    .filter((c): c is { type: "text"; text: string } => c.type === "text")
    .map((c) => c.text);
  return texts.join(" ");
}

/**
 * Heurística para detectar si un mensaje AI es un Test Plan y mostrar los
 * botones de copiar/descargar sin depender de metadatos del backend.
 */
export function looksLikeTestPlan(markdown: string): boolean {
  if (!markdown || markdown.length < 120) return false;
  const hasTitle = /(test\s*plan|plan\s+de\s+pruebas)/i.test(markdown);
  const hasTemplateSection =
    /(objetivo del plan de pruebas|informaci[oó]n general del proyecto|criterios de aceptaci[oó]n|casos de prueba)/i.test(
      markdown,
    );
  const hasCaseIds = /\bCP[-_ ]?\d{1,4}\b/i.test(markdown);
  return (
    (hasCaseIds && (hasTitle || hasTemplateSection)) || (hasTitle && hasCaseIds)
  );
}
