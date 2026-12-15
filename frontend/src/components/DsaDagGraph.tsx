import { PointerEvent, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Lock, Maximize2, RotateCcw, Unlock, ZoomIn, ZoomOut } from "lucide-react";
import { DsaRoadmap } from "../services/api";

interface DsaDagGraphProps {
  roadmap: DsaRoadmap;
}

interface PositionedNode {
  id: string;
  title: string;
  stage_number: number;
  availability_status: string;
  is_unlocked: boolean;
  mastery_state: string;
  x: number;
  y: number;
}

const NODE_W = 190;
const NODE_H = 44;
const COL_GAP = 250;
const ROW_GAP = 64;

export function DsaDagGraph({ roadmap }: DsaDagGraphProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [zoom, setZoom] = useState(0.9);
  const [pan, setPan] = useState({ x: 24, y: 24 });
  const [dragging, setDragging] = useState(false);
  const dragStart = useRef<{ x: number; y: number; panX: number; panY: number } | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(
    roadmap.nodes[0]?.id ?? null
  );

  const { nodes, nodeMap, bounds } = useMemo(() => {
    const byStage = new Map<number, typeof roadmap.nodes>();
    for (const n of roadmap.nodes) {
      const arr = byStage.get(n.stage_number) ?? [];
      arr.push(n);
      byStage.set(n.stage_number, arr);
    }

    const stages = Array.from(byStage.keys()).sort((a, b) => a - b);
    const positioned: PositionedNode[] = [];
    const map = new Map<string, PositionedNode>();
    let maxY = 200;

    stages.forEach((stage, colIdx) => {
      const list = byStage.get(stage) ?? [];
      list.forEach((n, rowIdx) => {
        const x = colIdx * COL_GAP + 20;
        const y = rowIdx * ROW_GAP + 40;
        if (y + NODE_H > maxY) maxY = y + NODE_H;
        const pn: PositionedNode = { ...n, x, y };
        positioned.push(pn);
        map.set(pn.id, pn);
      });
    });

    const maxX = Math.max(600, stages.length * COL_GAP + 40);
    return { nodes: positioned, nodeMap: map, bounds: { width: maxX, height: maxY + 40 } };
  }, [roadmap]);

  const selectedNode = selectedId ? nodeMap.get(selectedId) ?? null : null;

  const { prereqIds, dependentIds } = useMemo(() => {
    const pre = new Set<string>();
    const dep = new Set<string>();
    if (!selectedId) return { prereqIds: pre, dependentIds: dep };
    for (const edge of roadmap.edges) {
      if (edge.target_id === selectedId) pre.add(edge.source_id);
      if (edge.source_id === selectedId) dep.add(edge.target_id);
    }
    return { prereqIds: pre, dependentIds: dep };
  }, [roadmap.edges, selectedId]);

  const handlePointerDown = (e: PointerEvent<HTMLDivElement>) => {
    if ((e.target as HTMLElement).closest("button, a")) return;
    setDragging(true);
    dragStart.current = { x: e.clientX, y: e.clientY, panX: pan.x, panY: pan.y };
    e.currentTarget.setPointerCapture(e.pointerId);
  };

  const handlePointerMove = (e: PointerEvent<HTMLDivElement>) => {
    if (!dragging || !dragStart.current) return;
    setPan({
      x: dragStart.current.panX + (e.clientX - dragStart.current.x),
      y: dragStart.current.panY + (e.clientY - dragStart.current.y),
    });
  };

  const handlePointerUp = () => {
    setDragging(false);
    dragStart.current = null;
  };

  const handleFit = () => {
    const width = containerRef.current?.clientWidth ?? 800;
    const fitted = Math.max(0.35, Math.min(1.1, (width - 48) / bounds.width));
    setZoom(Number(fitted.toFixed(2)));
    setPan({ x: 16, y: 16 });
  };

  const handleReset = () => {
    setZoom(0.9);
    setPan({ x: 24, y: 24 });
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
      <div className="space-y-3 lg:col-span-8">
        {/* Toolbar with accessible button controls */}
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-3 py-2">
          <span className="font-mono text-xs text-[var(--text-secondary)]">
            Drag to pan · Zoom {Math.round(zoom * 100)}%
          </span>
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={() => setZoom((z) => Math.min(1.6, Number((z + 0.15).toFixed(2))))}
              aria-label="Zoom in graph"
              className="sb-press inline-flex min-h-[36px] items-center gap-1 rounded border border-[var(--border-default)] px-2.5 py-1 text-xs hover:bg-[var(--bg-subtle)]"
            >
              <ZoomIn className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">In</span>
            </button>
            <button
              type="button"
              onClick={() => setZoom((z) => Math.max(0.35, Number((z - 0.15).toFixed(2))))}
              aria-label="Zoom out graph"
              className="sb-press inline-flex min-h-[36px] items-center gap-1 rounded border border-[var(--border-default)] px-2.5 py-1 text-xs hover:bg-[var(--bg-subtle)]"
            >
              <ZoomOut className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Out</span>
            </button>
            <button
              type="button"
              onClick={handleFit}
              aria-label="Fit graph to screen"
              className="sb-press inline-flex min-h-[36px] items-center gap-1 rounded border border-[var(--border-default)] px-2.5 py-1 text-xs hover:bg-[var(--bg-subtle)]"
            >
              <Maximize2 className="h-3.5 w-3.5" />
              <span>Fit</span>
            </button>
            <button
              type="button"
              onClick={handleReset}
              aria-label="Reset graph position"
              className="sb-press inline-flex min-h-[36px] items-center gap-1 rounded border border-[var(--border-default)] px-2.5 py-1 text-xs hover:bg-[var(--bg-subtle)]"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Reset</span>
            </button>
          </div>
        </div>

        {/* Interactive Pan/Zoom Canvas */}
        <div
          ref={containerRef}
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
          role="region"
          aria-label="Interactive DSA prerequisite graph"
          className={`relative h-[460px] w-full touch-none overflow-hidden rounded-lg border border-[var(--border-default)] bg-[var(--bg-subtle)] ${
            dragging ? "cursor-grabbing" : "cursor-grab"
          }`}
        >
          <div
            style={{
              transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
              transformOrigin: "0 0",
              width: bounds.width,
              height: bounds.height,
            }}
            className="relative transition-transform duration-75"
          >
            <svg
              width={bounds.width}
              height={bounds.height}
              className="pointer-events-none absolute inset-0"
              aria-hidden="true"
            >
              {roadmap.edges.map((edge) => {
                const src = nodeMap.get(edge.source_id);
                const tgt = nodeMap.get(edge.target_id);
                if (!src || !tgt) return null;
                const isHighlighted =
                  selectedId !== null &&
                  (edge.target_id === selectedId || edge.source_id === selectedId);
                return (
                  <line
                    key={`${edge.source_id}-${edge.target_id}`}
                    x1={src.x + NODE_W}
                    y1={src.y + NODE_H / 2}
                    x2={tgt.x}
                    y2={tgt.y + NODE_H / 2}
                    stroke={isHighlighted ? "var(--color-accent)" : "var(--border-default)"}
                    strokeWidth={isHighlighted ? 2.25 : 1.25}
                    opacity={selectedId && !isHighlighted ? 0.35 : 0.95}
                  />
                );
              })}
            </svg>

            {nodes.map((node) => {
              const isSelected = node.id === selectedId;
              const isPrereq = prereqIds.has(node.id);
              const isDependent = dependentIds.has(node.id);

              let ringClass = "border-[var(--border-default)] bg-[var(--bg-surface)]";
              if (isSelected) {
                ringClass =
                  "border-[var(--color-primary)] bg-[var(--color-primary)] text-[var(--color-primary-fg)]";
              } else if (isPrereq) {
                ringClass =
                  "border-[var(--color-accent)] bg-[var(--bg-surface)] ring-2 ring-[var(--color-accent)]/30";
              } else if (isDependent) {
                ringClass = "border-[var(--color-primary)]/60 bg-[var(--bg-surface)]";
              }

              return (
                <button
                  key={node.id}
                  type="button"
                  onClick={() => setSelectedId(node.id)}
                  style={{ left: node.x, top: node.y, width: NODE_W, height: NODE_H }}
                  className={`sb-press absolute flex items-center justify-between gap-2 rounded-md border px-2.5 text-left text-xs font-medium ${ringClass} ${
                    !node.is_unlocked && !isSelected ? "opacity-75" : ""
                  }`}
                >
                  <span className="truncate">{node.title}</span>
                  {node.is_unlocked ? (
                    <Unlock className="h-3.5 w-3.5 shrink-0 text-[var(--color-success)]" />
                  ) : (
                    <Lock className="h-3.5 w-3.5 shrink-0 opacity-70" />
                  )}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Focused Node Detail Panel */}
      <aside className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-4">
        {selectedNode ? (
          <>
            <div>
              <p className="font-mono text-[11px] uppercase text-[var(--color-accent)]">
                Stage {selectedNode.stage_number} · {selectedNode.availability_status}
              </p>
              <h2 className="mt-1 text-lg font-semibold">{selectedNode.title}</h2>
              <p className="mt-1 font-mono text-xs text-[var(--text-secondary)]">
                State: {selectedNode.mastery_state} ·{" "}
                {selectedNode.is_unlocked ? "Unlocked" : "Locked"}
              </p>
            </div>

            <div>
              <h3 className="font-mono text-xs font-semibold uppercase text-[var(--text-secondary)]">
                Prerequisites ({prereqIds.size})
              </h3>
              {prereqIds.size === 0 ? (
                <p className="mt-1 text-xs text-[var(--text-secondary)]">None (entry topic).</p>
              ) : (
                <ul className="mt-1.5 space-y-1">
                  {Array.from(prereqIds).map((pid) => {
                    const p = nodeMap.get(pid);
                    if (!p) return null;
                    return (
                      <li key={pid}>
                        <button
                          type="button"
                          onClick={() => setSelectedId(pid)}
                          className="w-full rounded border border-[var(--color-accent)]/40 px-2.5 py-1.5 text-left text-xs hover:bg-[var(--bg-subtle)]"
                        >
                          {p.title}
                        </button>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>

            <div>
              <h3 className="font-mono text-xs font-semibold uppercase text-[var(--text-secondary)]">
                Unlocks ({dependentIds.size})
              </h3>
              {dependentIds.size === 0 ? (
                <p className="mt-1 text-xs text-[var(--text-secondary)]">Terminal branch topic.</p>
              ) : (
                <ul className="mt-1.5 space-y-1">
                  {Array.from(dependentIds).map((did) => {
                    const d = nodeMap.get(did);
                    if (!d) return null;
                    return (
                      <li key={did}>
                        <button
                          type="button"
                          onClick={() => setSelectedId(did)}
                          className="w-full rounded border border-[var(--border-default)] px-2.5 py-1.5 text-left text-xs hover:bg-[var(--bg-subtle)]"
                        >
                          {d.title}
                        </button>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>

            <Link
              to={`/dsa/topics/${selectedNode.id}`}
              className="sb-press inline-block w-full rounded-md bg-[var(--color-primary)] px-4 py-2 text-center text-xs font-semibold text-[var(--color-primary-fg)]"
            >
              Open Topic Workspace
            </Link>
          </>
        ) : (
          <p className="text-xs text-[var(--text-secondary)]">
            Select any topic node in the DAG to inspect prerequisites and status.
          </p>
        )}
      </aside>
    </div>
  );
}
