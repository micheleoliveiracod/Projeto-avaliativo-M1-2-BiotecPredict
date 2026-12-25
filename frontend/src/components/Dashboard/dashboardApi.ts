/** Consulta os dados exibidos no dashboard. */

export interface Batch {
  id: number
  upload_date: string
  compliance_score: number | null
  risk_prediction: string | null
  status: string
}

export interface SensorMetrics {
  average: number
  ideal_min: number
  ideal_max: number
  acceptable_min: number
  acceptable_max: number
  count: number
  out_of_range: number
  exceeds_tolerance: boolean
}

export interface Compliance {
  compliance_score: number
  classification: string
  sensor_metrics: Record<string, SensorMetrics>
}

export interface Prediction {
  risk_prediction: string
  confidence_score: number
}

export interface DashboardData {
  batches: Batch[]
  batch: Batch | null // lote a que os indicadores se referem
  compliance: Compliance | null
  prediction: Prediction | null
  error: string | null
}

const PAGE_SIZE = 500

const getJson = async <T>(path: string): Promise<T> => {
  const response = await fetch(`/api/v1${path}`)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return response.json()
}

const fetchAllBatches = async (): Promise<Batch[]> => {
  const batches: Batch[] = []
  let page: Batch[]
  do {
    page = await getJson<Batch[]>(`/batches?skip=${batches.length}&limit=${PAGE_SIZE}`)
    batches.push(...page)
  } while (page.length === PAGE_SIZE)
  return batches
}

/** Carrega o histórico e os indicadores do lote escolhido ou, sem escolha, do concluído mais recente. */
export const fetchDashboard = async (batchId: number | null = null): Promise<DashboardData> => {
  const batches = await fetchAllBatches()
  const batch =
    batches.find(({ id }) => id === batchId) ?? batches.find(({ status }) => status === 'COMPLETED') ?? null
  if (!batch) return { batches, batch, compliance: null, prediction: null, error: null }

  const [compliance, prediction] = await Promise.allSettled([
    getJson<Compliance>(`/compliance/${batch.id}`),
    getJson<Prediction>(`/prediction/${batch.id}`),
  ])
  const failed = compliance.status === 'rejected' || prediction.status === 'rejected'

  return {
    batches,
    batch,
    compliance: compliance.status === 'fulfilled' ? compliance.value : null,
    prediction: prediction.status === 'fulfilled' ? prediction.value : null,
    error: failed ? `Não foi possível carregar todos os indicadores do lote ${batch.id}.` : null,
  }
}
