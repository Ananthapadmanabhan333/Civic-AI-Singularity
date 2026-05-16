'use client'

import clsx from 'clsx'

interface Node {
  id: string
  label: string
  x: number
  y: number
  status: 'online' | 'offline' | 'degraded' | 'critical'
  size?: 'sm' | 'md' | 'lg'
}

interface Edge {
  from: string
  to: string
  weight?: number
  status?: 'active' | 'degraded' | 'down'
}

interface NetworkGraphProps {
  nodes: Node[]
  edges: Edge[]
  className?: string
  width?: number
  height?: number
}

const nodeColors = {
  online: 'fill-env-green stroke-env-green/30',
  offline: 'fill-gray-600 stroke-gray-600/30',
  degraded: 'fill-grid-gold stroke-grid-gold/30',
  critical: 'fill-emergency-red stroke-emergency-red/30',
}

const edgeColors = {
  active: 'stroke-cyber-blue/20',
  degraded: 'stroke-grid-gold/20',
  down: 'stroke-emergency-red/20',
}

function generateDefaultNodes(): Node[] {
  return [
    { id: 'core', label: 'Core Grid', x: 200, y: 50, status: 'online', size: 'lg' },
    { id: 'energy', label: 'Energy', x: 100, y: 120, status: 'online' },
    { id: 'water', label: 'Water', x: 300, y: 120, status: 'degraded' },
    { id: 'transport', label: 'Transport', x: 50, y: 200, status: 'online' },
    { id: 'comms', label: 'Comms', x: 200, y: 190, status: 'online' },
    { id: 'health', label: 'Healthcare', x: 350, y: 200, status: 'online' },
    { id: 'env', label: 'Environment', x: 120, y: 270, status: 'online' },
    { id: 'security', label: 'Security', x: 280, y: 270, status: 'online' },
  ]
}

function generateDefaultEdges(): Edge[] {
  return [
    { from: 'core', to: 'energy', weight: 1, status: 'active' },
    { from: 'core', to: 'water', weight: 0.8, status: 'degraded' },
    { from: 'core', to: 'transport', weight: 1, status: 'active' },
    { from: 'core', to: 'comms', weight: 1, status: 'active' },
    { from: 'core', to: 'health', weight: 0.9, status: 'active' },
    { from: 'energy', to: 'transport', weight: 0.6, status: 'active' },
    { from: 'energy', to: 'env', weight: 0.5, status: 'active' },
    { from: 'comms', to: 'security', weight: 1, status: 'active' },
    { from: 'comms', to: 'health', weight: 0.7, status: 'active' },
    { from: 'water', to: 'env', weight: 0.6, status: 'active' },
    { from: 'transport', to: 'security', weight: 0.4, status: 'active' },
  ]
}

export function NetworkGraph({
  nodes: propNodes,
  edges: propEdges,
  className,
  width = 400,
  height = 320,
}: NetworkGraphProps) {
  const nodes = propNodes || generateDefaultNodes()
  const edges = propEdges || generateDefaultEdges()

  const sizeMap = { sm: 4, md: 6, lg: 8 }

  return (
    <div className={clsx('relative', className)}>
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" className="overflow-visible">
        {edges.map((edge, i) => {
          const fromNode = nodes.find((n) => n.id === edge.from)
          const toNode = nodes.find((n) => n.id === edge.to)
          if (!fromNode || !toNode) return null
          return (
            <line
              key={`edge-${i}`}
              x1={fromNode.x}
              y1={fromNode.y}
              x2={toNode.x}
              y2={toNode.y}
              className={edgeColors[edge.status || 'active']}
              strokeWidth={(edge.weight || 0.5) * 2}
              strokeLinecap="round"
            />
          )
        })}
        {nodes.map((node) => {
          const s = sizeMap[node.size || 'md']
          return (
            <g key={node.id}>
              <circle
                cx={node.x}
                cy={node.y}
                r={s + 4}
                className="fill-gray-900/80 stroke-gray-700/30"
                strokeWidth="1"
              />
              <circle
                cx={node.x}
                cy={node.y}
                r={s}
                className={clsx(nodeColors[node.status])}
                strokeWidth="2"
              />
              <text
                x={node.x}
                y={node.y + s + 14}
                textAnchor="middle"
                className="fill-gray-400 text-[8px] font-mono"
              >
                {node.label}
              </text>
            </g>
          )
        })}
      </svg>
    </div>
  )
}
