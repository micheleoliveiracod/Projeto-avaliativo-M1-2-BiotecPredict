import React, { useCallback, useEffect, useRef, useState } from 'react'
import { Batch, DashboardData, SensorMetrics, fetchDashboard } from './dashboardApi'
import './Dashboard.css'

/** Painel com os indicadores de um lote, por padrão o último concluído, e o histórico de lotes. */

type Tone = 'ok' | 'warn' | 'critical' | 'neutral'

interface DashboardProps {
  refreshInterval?: number // milissegundos
}

const ITEMS_PER_PAGE = 10
const DAY_MS = 24 * 60 * 60 * 1000
const NO_DATA = 'Sem dados'
const EMPTY_DATA: DashboardData = { batches: [], batch: null, compliance: null, prediction: null, error: null }
const INITIAL_FILTERS = { scoreRange: 'all', dateRange: 'all' }

const SENSORS = [
  { key: 'temperature', name: 'Temperatura', unit: '°C', decimals: 1 },
  { key: 'ph', name: 'pH', unit: '', decimals: 2 },
  { key: 'dissolved_oxygen', name: 'Oxigênio Dissolvido', unit: '%', decimals: 1 },
  { key: 'pressure', name: 'Pressão', unit: 'bar', decimals: 2 },
  { key: 'agitator_speed', name: 'Velocidade do Agitador', unit: 'RPM', decimals: 0 },
]

const STATUS_DESCRIPTIONS: Record<string, string> = {
  ACCEPTABLE: 'Qualidade geral dentro do esperado',
  WARNING: 'Atenção necessária - desvios detectados',
  CRITICAL: 'Intervenção imediata recomendada',
}

const RISK_DESCRIPTIONS: Record<string, string> = {
  LOW_RISK: 'Processo dentro dos parâmetros esperados',
  MEDIUM_RISK: 'Desvios moderados detectados',
  HIGH_RISK: 'Risco significativo de falha de processo',
}

const classifyComplianceScore = (score: number): string => {
  if (score >= 80) return 'ACCEPTABLE'
  if (score >= 45) return 'WARNING'
  return 'CRITICAL'
}

const getStatusTone = (status?: string): Tone => {
  switch (status) {
    case 'ACCEPTABLE':
      return 'ok'
    case 'WARNING':
      return 'warn'
    case 'CRITICAL':
      return 'critical'
    default:
      return 'neutral'
  }
}

const getRiskTone = (risk?: string | null): Tone => {
  switch (risk) {
    case 'LOW_RISK':
      return 'ok'
    case 'MEDIUM_RISK':
      return 'warn'
    case 'HIGH_RISK':
      return 'critical'
    default:
      return 'neutral'
  }
}

const semaphoreVars = (tone: Tone): React.CSSProperties =>
  ({
    '--badge-bg': `var(--${tone}-bg)`,
    '--badge-border': `var(--${tone}-border)`,
    '--badge-fg': `var(--${tone}-fg)`,
    '--badge-strong': `var(--${tone}-strong)`,
  }) as React.CSSProperties

const formatDate = (value: string): string =>
  new Date(value).toLocaleDateString('pt-BR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })

const matchesScore = ({ compliance_score: score }: Batch, range: string): boolean =>
  range === 'all' || (score != null && classifyComplianceScore(score) === range)

const matchesDate = ({ upload_date }: Batch, range: string): boolean => {
  const date = new Date(upload_date)
  const now = new Date()
  switch (range) {
    case 'today':
      return date.toDateString() === now.toDateString()
    case 'week':
      return now.getTime() - date.getTime() < 7 * DAY_MS
    case 'month':
      return now.getTime() - date.getTime() < 30 * DAY_MS
    default:
      return true
  }
}

interface SensorCardProps {
  name: string
  unit: string
  decimals: number
  metrics?: SensorMetrics
}

const SensorCard: React.FC<SensorCardProps> = ({ name, unit, decimals, metrics }) => {
  const renderRange = (sensor: SensorMetrics) => {
    const { average, acceptable_min, acceptable_max, ideal_min, ideal_max } = sensor
    const position = ((average - acceptable_min) / (acceptable_max - acceptable_min)) * 100
    return (
      <div className="sensor-range">
        <p className="range-text">
          Aceitável: {acceptable_min} – {acceptable_max} {unit} | Ideal: {ideal_min} – {ideal_max} {unit}
        </p>
        {sensor.exceeds_tolerance && (
          <p className="range-alert">
            {sensor.out_of_range} de {sensor.count} leituras fora da faixa aceitável
          </p>
        )}
        <div className="range-bar">
          <div
            className="range-fill"
            style={{
              width: `${Math.max(0, Math.min(100, position))}%`,
              backgroundColor: sensor.exceeds_tolerance ? 'var(--critical-fg)' : 'var(--ok-fg)',
            }}
          />
        </div>
      </div>
    )
  }

  return (
    <div className="sensor-card">
      <div className="sensor-header">
        <h3 className="sensor-name">{name}</h3>
        <span className="sensor-unit">{unit || '-'}</span>
      </div>
      <div className="sensor-value-display">
        <span className="sensor-value">{metrics ? metrics.average.toFixed(decimals) : '—'}</span>
      </div>
      {metrics && renderRange(metrics)}
    </div>
  )
}

interface FilterSelectProps {
  id: string
  label: string
  value: string
  options: [value: string, label: string][]
  onChange: (value: string) => void
}

const FilterSelect: React.FC<FilterSelectProps> = ({ id, label, value, options, onChange }) => (
  <div className="filter-group">
    <label htmlFor={id} className="filter-label">
      {label}
    </label>
    <select id={id} className="filter-select" value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="all">Todos</option>
      {options.map(([optionValue, optionLabel]) => (
        <option key={optionValue} value={optionValue}>
          {optionLabel}
        </option>
      ))}
    </select>
  </div>
)

const Dashboard: React.FC<DashboardProps> = ({ refreshInterval = 30000 }) => {
  const [data, setData] = useState<DashboardData>(EMPTY_DATA)
  const [isLoading, setIsLoading] = useState(true)
  const [filters, setFilters] = useState(INITIAL_FILTERS)
  const [requestedPage, setRequestedPage] = useState(1)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const lastRequest = useRef(0)
  const batchHeading = useRef<HTMLParagraphElement>(null)

  const refresh = useCallback(async () => {
    const request = ++lastRequest.current
    try {
      const loaded = await fetchDashboard(selectedId)
      if (request === lastRequest.current) setData(loaded)
    } catch {
      if (request !== lastRequest.current) return
      // Indicadores antigos são ocultados para não sugerir um estado que não foi confirmado.
      setData(({ batches }) => ({
        ...EMPTY_DATA,
        batches,
        error: 'Não foi possível carregar os dados do dashboard.',
      }))
    } finally {
      setIsLoading(false)
    }
  }, [selectedId])

  useEffect(() => {
    refresh()
    const interval = setInterval(refresh, refreshInterval)
    return () => clearInterval(interval)
  }, [refresh, refreshInterval])

  const changeFilter = (name: keyof typeof INITIAL_FILTERS) => (value: string) => {
    setFilters((current) => ({ ...current, [name]: value }))
    setRequestedPage(1)
  }

  const showBatch = (id: number | null) => {
    setSelectedId(id)
    batchHeading.current?.focus()
  }

  if (isLoading) {
    return (
      <div className="dashboard-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Carregando dashboard...</p>
        </div>
      </div>
    )
  }

  const { batches, batch: shownBatch, compliance, prediction, error } = data
  const filteredBatches = batches.filter(
    (batch) =>
      matchesScore(batch, filters.scoreRange) && matchesDate(batch, filters.dateRange),
  )
  const totalPages = Math.max(1, Math.ceil(filteredBatches.length / ITEMS_PER_PAGE))
  const currentPage = Math.min(requestedPage, totalPages)
  const visibleBatches = filteredBatches.slice((currentPage - 1) * ITEMS_PER_PAGE, currentPage * ITEMS_PER_PAGE)

  const statusVars = semaphoreVars(getStatusTone(compliance?.classification))
  const riskVars = semaphoreVars(getRiskTone(prediction?.risk_prediction))

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <h2 className="dashboard-title">Dashboard Analítico</h2>
        <p className="dashboard-subtitle">Monitoramento de Processos de Manufatura</p>
      </div>

      {error && (
        <div className="error-banner" role="alert">
          <p>{error}</p>
          <button onClick={refresh} className="retry-button">
            Tentar Novamente
          </button>
        </div>
      )}

      <div className="shown-batch">
        <p className="shown-batch-title" ref={batchHeading} tabIndex={-1} aria-live="polite">
          {shownBatch
            ? `Lote ${shownBatch.id}, enviado em ${formatDate(shownBatch.upload_date)}`
            : 'Nenhum lote em exibição'}
        </p>
        {selectedId !== null && (
          <button className="secondary-button" onClick={() => showBatch(null)}>
            Ver lote mais recente
          </button>
        )}
      </div>

      <div className="kpi-row">
        <div className="kpi-card compliance-card">
          <div className="card-header">
            <h2 className="card-title">Compliance Score</h2>
            <span className="card-badge" style={statusVars}>
              {compliance?.classification ?? NO_DATA}
            </span>
          </div>
          <div className="card-content">
            <div className="score-display">
              <div className="score-circle" style={statusVars}>
                <span className="score-value">{compliance?.compliance_score ?? '—'}</span>
                <span className="score-unit">/100</span>
              </div>
            </div>
            <div className="score-description">
              <p className="description-text">
                {compliance ? STATUS_DESCRIPTIONS[compliance.classification] : 'Nenhum score disponível'}
              </p>
            </div>
          </div>
        </div>

        <div className="kpi-card risk-card">
          <div className="card-header">
            <h2 className="card-title">Predição de Risco</h2>
            <span className="card-badge" style={riskVars}>
              {prediction?.risk_prediction ?? NO_DATA}
            </span>
          </div>
          <div className="card-content">
            <div className="risk-display">
              <div className="risk-indicator" style={riskVars}></div>
              <div className="risk-info">
                <p className="risk-label">Confiança</p>
                <p className="risk-value">{prediction ? `${(prediction.confidence_score * 100).toFixed(1)}%` : '—'}</p>
              </div>
            </div>
            <div className="risk-description">
              <p className="description-text">
                {prediction ? RISK_DESCRIPTIONS[prediction.risk_prediction] : 'Nenhuma predição disponível'}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="charts-row">
        <h2 className="section-title">Variáveis de Sensores</h2>
        <div className="sensor-grid">
          {SENSORS.map(({ key, ...sensor }) => (
            <SensorCard key={key} {...sensor} metrics={compliance?.sensor_metrics[key]} />
          ))}
        </div>
      </div>

      <div className="batch-history-section">
        <h2 className="section-title">Histórico de Batches</h2>

        <div className="filters-row">
          <FilterSelect
            id="score-filter"
            label="Score"
            value={filters.scoreRange}
            onChange={changeFilter('scoreRange')}
            options={[
              ['ACCEPTABLE', 'Aceitável (80-100)'],
              ['WARNING', 'Aviso (45-79)'],
              ['CRITICAL', 'Crítico (0-44)'],
            ]}
          />
          <FilterSelect
            id="date-filter"
            label="Período"
            value={filters.dateRange}
            onChange={changeFilter('dateRange')}
            options={[
              ['today', 'Hoje'],
              ['week', 'Última Semana'],
              ['month', 'Último Mês'],
            ]}
          />
        </div>

        <div className="table-container">
          {visibleBatches.length > 0 ? (
            <table className="batch-table">
              <thead>
                <tr>
                  <th>ID do Batch</th>
                  <th>Data de Upload</th>
                  <th>Compliance Score</th>
                  <th>Predição de Risco</th>
                  <th>Status</th>
                  <th>Detalhes</th>
                </tr>
              </thead>
              <tbody>
                {visibleBatches.map((batch) => (
                  <tr key={batch.id} className={batch.id === shownBatch?.id ? 'table-row shown' : 'table-row'}>
                    <td className="table-cell batch-id">{batch.id}</td>
                    <td className="table-cell">{formatDate(batch.upload_date)}</td>
                    <td className="table-cell">
                      <span
                        className="score-badge"
                        style={semaphoreVars(
                          batch.compliance_score != null
                            ? getStatusTone(classifyComplianceScore(batch.compliance_score))
                            : 'neutral',
                        )}
                      >
                        {batch.compliance_score ?? '—'}
                      </span>
                    </td>
                    <td className="table-cell">
                      <span className="risk-badge" style={semaphoreVars(getRiskTone(batch.risk_prediction))}>
                        {batch.risk_prediction ?? '—'}
                      </span>
                    </td>
                    <td className="table-cell">
                      <span className="status-badge">{batch.status}</span>
                    </td>
                    <td className="table-cell">
                      <button
                        className="secondary-button"
                        aria-label={`Ver detalhes do lote ${batch.id}`}
                        aria-pressed={batch.id === shownBatch?.id}
                        onClick={() => showBatch(batch.id)}
                      >
                        Ver detalhes
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="empty-state">
              <p>
                {batches.length > 0 ? 'Nenhum batch encontrado com os filtros selecionados' : 'Nenhum batch enviado'}
              </p>
            </div>
          )}
        </div>

        {totalPages > 1 && (
          <div className="pagination">
            <button
              className="secondary-button"
              onClick={() => setRequestedPage(currentPage - 1)}
              disabled={currentPage === 1}
            >
              ← Anterior
            </button>
            <div className="pagination-info">
              Página {currentPage} de {totalPages}
            </div>
            <button
              className="secondary-button"
              onClick={() => setRequestedPage(currentPage + 1)}
              disabled={currentPage === totalPages}
            >
              Próxima →
            </button>
          </div>
        )}
      </div>

      <div className="disclaimer">
        <p>
          <strong>Aviso:</strong> Esta análise é baseada em dados históricos de manufatura.
          Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação.
        </p>
      </div>
    </div>
  )
}

export default Dashboard
