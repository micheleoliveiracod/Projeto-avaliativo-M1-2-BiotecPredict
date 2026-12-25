import { beforeEach, afterEach, describe, expect, it, vi } from 'vitest'
import { act, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import Dashboard from './Dashboard'
import { Batch } from './dashboardApi'

const metrics = (average: number, acceptable: [number, number], ideal: [number, number], outOfRange = 0) => ({
  average,
  acceptable_min: acceptable[0],
  acceptable_max: acceptable[1],
  ideal_min: ideal[0],
  ideal_max: ideal[1],
  count: 20,
  out_of_range: outOfRange,
  exceeds_tolerance: outOfRange > 2,
})

const COMPLIANCE = {
  compliance_score: 85,
  classification: 'ACCEPTABLE',
  sensor_metrics: {
    temperature: metrics(25, [20, 30], [24, 26]),
    ph: metrics(7, [6.5, 7.5], [6.8, 7.2], 20),
    dissolved_oxygen: metrics(87, [70, 100], [80, 95]),
    pressure: metrics(5, [4.5, 6], [4.8, 5.5]),
    agitator_speed: metrics(260, [200, 300], [240, 280]),
  },
}
const PREDICTION = { risk_prediction: 'MEDIUM_RISK', confidence_score: 0.95 }

const batch = (id: number, overrides: Partial<Batch> = {}): Batch => ({
  id,
  upload_date: '2026-05-27T10:00:00Z',
  compliance_score: 85,
  risk_prediction: 'LOW_RISK',
  status: 'COMPLETED',
  ...overrides,
})
const batchList = (length: number) => Array.from({ length }, (_, index) => batch(length - index))

const fetchMock = vi.fn()

/** Simula a API; uma resposta nula representa erro 500. */
const mockApi = (batches: Batch[] | null, compliance: unknown = COMPLIANCE, prediction: unknown = PREDICTION) =>
  fetchMock.mockImplementation(async (input: string) => {
    const url = new URL(input, 'http://localhost')
    let body: unknown = prediction
    if (url.pathname.endsWith('/batches')) {
      const skip = Number(url.searchParams.get('skip'))
      body = batches && batches.slice(skip, skip + Number(url.searchParams.get('limit')))
    } else if (url.pathname.includes('/compliance/')) {
      body = compliance
    }
    return { ok: body !== null, status: body === null ? 500 : 200, json: async () => body }
  })

const card = (title: string) => within(screen.getByRole('heading', { name: title }).closest('.kpi-card') as HTMLElement)
const rowIds = () => screen.queryAllByRole('row').slice(1).map((row) => within(row).getAllByRole('cell')[0].textContent)

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
  fetchMock.mockReset()
})

describe('indicadores', () => {
  it('mostra score, risco, confiança e disclaimer', async () => {
    mockApi([batch(1)])
    render(<Dashboard />)

    expect(await screen.findByText('ACCEPTABLE')).toBeInTheDocument()
    expect(card('Predição de Risco').getByText('MEDIUM_RISK')).toBeInTheDocument()
    expect(screen.getByText('95.0%')).toBeInTheDocument()
    expect(screen.getByText(/A decisão final sobre ações corretivas é sempre da Supervisão/)).toBeInTheDocument()
  })

  it('não sugere processo saudável sem lotes', async () => {
    mockApi([])
    render(<Dashboard />)

    expect(await screen.findByText('Nenhum batch enviado')).toBeInTheDocument()
    expect(screen.getAllByText('Sem dados')).toHaveLength(2)
    expect(screen.queryByText('ACCEPTABLE')).not.toBeInTheDocument()
    expect(screen.queryByText('LOW_RISK')).not.toBeInTheDocument()
  })

  it('avisa quando um indicador falha e mantém o outro', async () => {
    mockApi([batch(7)], null)
    render(<Dashboard />)

    expect(await screen.findByRole('alert')).toHaveTextContent('lote 7')
    expect(card('Compliance Score').getByText('Sem dados')).toBeInTheDocument()
    expect(card('Predição de Risco').getByText('MEDIUM_RISK')).toBeInTheDocument()
  })

  it('permite tentar de novo após falha geral', async () => {
    mockApi(null)
    render(<Dashboard />)
    const retry = await screen.findByRole('button', { name: 'Tentar Novamente' })

    mockApi([batch(1)])
    await userEvent.click(retry)

    expect(await screen.findByText('ACCEPTABLE')).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('ignora lote não concluído ao escolher o mais recente', async () => {
    mockApi([batch(9, { status: 'PROCESSING', compliance_score: null }), batch(8)])
    render(<Dashboard />)

    await screen.findByText('ACCEPTABLE')
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/compliance/8')
  })

  it('sinaliza sensor que oscila fora da faixa com média normal', async () => {
    mockApi([batch(1)])
    render(<Dashboard />)

    const sensor = (await screen.findByText('7.00')).closest('.sensor-card') as HTMLElement
    expect(sensor.querySelector('.range-fill')).toHaveStyle({ backgroundColor: 'var(--critical-fg)' })
    expect(sensor).toHaveTextContent('20 de 20 leituras fora da faixa aceitável')
  })
})

describe('detalhes de um lote', () => {
  it('mostra os indicadores do lote escolhido e volta ao mais recente', async () => {
    mockApi(batchList(3))
    render(<Dashboard />)
    expect(await screen.findByText(/^Lote 3, enviado em/)).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Ver detalhes do lote 1' }))

    expect(await screen.findByText(/^Lote 1, enviado em/)).toHaveFocus()
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/compliance/1')
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/prediction/1')
    expect(screen.getByRole('button', { name: 'Ver detalhes do lote 1' })).toHaveAttribute('aria-pressed', 'true')

    await userEvent.click(screen.getByRole('button', { name: 'Ver lote mais recente' }))

    expect(await screen.findByText(/^Lote 3, enviado em/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Ver lote mais recente' })).not.toBeInTheDocument()
  })

  it('mantém o lote escolhido na atualização automática', async () => {
    vi.useFakeTimers()
    mockApi(batchList(3))
    render(<Dashboard refreshInterval={1000} />)
    await act(() => vi.advanceTimersByTimeAsync(0))
    act(() => screen.getByRole('button', { name: 'Ver detalhes do lote 2' }).click())
    await act(() => vi.advanceTimersByTimeAsync(0))
    mockApi(batchList(4))

    await act(() => vi.advanceTimersByTimeAsync(1000))

    expect(rowIds()).toContain('4')
    expect(screen.getByText(/^Lote 2, enviado em/)).toBeInTheDocument()
  })

  it('descarta a resposta atrasada de um lote anterior', async () => {
    mockApi(batchList(3))
    render(<Dashboard />)
    await screen.findByText(/^Lote 3, enviado em/)
    const respond = fetchMock.getMockImplementation()!
    let release = () => {}
    const delay = new Promise<void>((resolve) => (release = resolve))
    fetchMock.mockImplementation(async (url: string) => {
      if (url.endsWith('/compliance/1')) await delay
      return respond(url)
    })

    await userEvent.click(screen.getByRole('button', { name: 'Ver detalhes do lote 1' }))
    await userEvent.click(screen.getByRole('button', { name: 'Ver detalhes do lote 2' }))
    await screen.findByText(/^Lote 2, enviado em/)
    await act(async () => release())

    expect(screen.getByText(/^Lote 2, enviado em/)).toBeInTheDocument()
  })
})

describe('histórico', () => {
  it('carrega além do limite de uma página da API', async () => {
    mockApi(batchList(501))
    render(<Dashboard />)

    expect(await screen.findByText('Página 1 de 51')).toBeInTheDocument()
  })

  it('mantém a página atual na atualização automática', async () => {
    vi.useFakeTimers()
    mockApi(batchList(15))
    render(<Dashboard refreshInterval={1000} />)
    await act(() => vi.advanceTimersByTimeAsync(0))
    act(() => screen.getByText('Próxima →').click())
    expect(screen.getByText('Página 2 de 2')).toBeInTheDocument()

    await act(() => vi.advanceTimersByTimeAsync(1000))

    expect(fetchMock.mock.calls.filter(([url]) => url.includes('/batches')).length).toBe(2)
    expect(screen.getByText('Página 2 de 2')).toBeInTheDocument()
  })

  it('volta à primeira página ao filtrar', async () => {
    mockApi(batchList(25))
    render(<Dashboard />)
    await userEvent.click(await screen.findByText('Próxima →'))
    await userEvent.selectOptions(screen.getByLabelText('Score'), 'ACCEPTABLE')

    expect(screen.getByText('Página 1 de 3')).toBeInTheDocument()
  })

  it.each([
    ['ACCEPTABLE', ['4']],
    ['WARNING', ['3']],
    ['CRITICAL', ['2']],
  ])('filtra por score %s sem incluir lotes sem score', async (range, expected) => {
    mockApi([80, 45, 44.99, null].map((score, index) => batch(4 - index, { compliance_score: score })))
    render(<Dashboard />)
    await userEvent.selectOptions(await screen.findByLabelText('Score'), range)

    expect(rowIds()).toEqual(expected)
  })

  it('filtra por período', async () => {
    mockApi([batch(2, { upload_date: new Date().toISOString() }), batch(1, { upload_date: '2020-01-01T00:00:00Z' })])
    render(<Dashboard />)
    await userEvent.selectOptions(await screen.findByLabelText('Período'), 'today')

    expect(rowIds()).toEqual(['2'])
  })
})
