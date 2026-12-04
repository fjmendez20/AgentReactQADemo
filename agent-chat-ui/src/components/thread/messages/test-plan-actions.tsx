"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Copy, CopyCheck, FileDown } from "lucide-react";
import { toast } from "sonner";
import { TooltipIconButton } from "../tooltip-icon-button";

/** Genera un nombre de archivo seguro a partir del título del Test Plan. */
function testPlanFilename(markdown: string): string {
  const heading = markdown.match(/^#{1,6}\s+(.+)$/m)?.[1]?.trim();
  const base = (heading ?? "test-plan")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60);
  return `${base || "test-plan"}.md`;
}

/** Botones para copiar o descargar el Markdown generado por el agente. */
export function TestPlanActions({
  markdown,
  disabled = false,
}: {
  markdown: string;
  disabled?: boolean;
}) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async (e: React.MouseEvent<HTMLButtonElement>) => {
    e.stopPropagation();
    try {
      await navigator.clipboard.writeText(markdown);
      setCopied(true);
      toast.success("Markdown copiado");
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error("No se pudo copiar el Markdown");
    }
  };

  const handleDownload = (e: React.MouseEvent<HTMLButtonElement>) => {
    e.stopPropagation();
    const blob = new Blob([markdown], {
      type: "text/markdown;charset=utf-8",
    });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = testPlanFilename(markdown);
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    toast.success("Descarga iniciada");
  };

  return (
    <>
      <TooltipIconButton
        tooltip="Copiar Markdown"
        onClick={handleCopy}
        disabled={disabled}
      >
        <AnimatePresence
          mode="wait"
          initial={false}
        >
          {copied ? (
            <motion.div
              key="check"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.15 }}
            >
              <CopyCheck className="text-green-500" />
            </motion.div>
          ) : (
            <motion.div
              key="copy"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.15 }}
            >
              <Copy />
            </motion.div>
          )}
        </AnimatePresence>
      </TooltipIconButton>
      <TooltipIconButton
        tooltip="Descargar .md"
        onClick={handleDownload}
        disabled={disabled}
      >
        <FileDown />
      </TooltipIconButton>
    </>
  );
}
