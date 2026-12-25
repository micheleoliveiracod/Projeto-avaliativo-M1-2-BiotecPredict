import { beforeEach, afterEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import UploadCard from './UploadCard'

const fetchMock = vi.fn()
const RESULT = { id: 42, rows_read: 10, rows_discarded: 0 }

const respond = (status: number, body: unknown) => ({ ok: status < 400, status, json: async () => body })
const csv = (name = 'lote.csv') => new File(['dados'], name, { type: 'text/csv' })
const input = () => screen.getByLabelText('Selecionar arquivo CSV') as HTMLInputElement
const dropArea = () => screen.getByRole('button')

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  vi.unstubAllGlobals()
  fetchMock.mockReset()
})

describe('UploadCard', () => {
  it.each(['lote.csv', 'LOTE.CSV'])('envia %s e informa o resultado', async (name) => {
    fetchMock.mockResolvedValue(respond(200, RESULT))
    const onUploadSuccess = vi.fn()
    render(<UploadCard onUploadSuccess={onUploadSuccess} />)
    await userEvent.upload(input(), csv(name))

    expect(await screen.findByRole('status')).toHaveTextContent('ID do batch: 42')
    expect(fetchMock.mock.calls[0][0]).toBe('/api/v1/upload')
    expect(onUploadSuccess).toHaveBeenCalledWith(RESULT)
  })

  it('informa leituras descartadas', async () => {
    fetchMock.mockResolvedValue(respond(200, { ...RESULT, rows_discarded: 3 }))
    render(<UploadCard />)
    await userEvent.upload(input(), csv())

    expect(await screen.findByRole('status')).toHaveTextContent('3 de 10 leituras foram descartadas')
  })

  it('recusa outras extensões e arquivos acima de 10MB', async () => {
    render(<UploadCard />)
    fireEvent.drop(dropArea(), { dataTransfer: { files: [csv('lote.txt')] } })
    expect(await screen.findByRole('alert')).toHaveTextContent('CSV válido')

    const large = csv()
    Object.defineProperty(large, 'size', { value: 10 * 1024 * 1024 + 1 })
    fireEvent.drop(dropArea(), { dataTransfer: { files: [large] } })
    expect(await screen.findByRole('alert')).toHaveTextContent('muito grande')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('mostra o motivo da recusa e permite reenviar o mesmo arquivo', async () => {
    fetchMock.mockResolvedValueOnce(respond(400, { detail: 'Arquivo CSV vazio' }))
    render(<UploadCard />)
    await userEvent.upload(input(), csv())
    expect(await screen.findByRole('alert')).toHaveTextContent('Arquivo CSV vazio')
    expect(input().value).toBe('')

    fetchMock.mockResolvedValueOnce(respond(200, RESULT))
    await userEvent.upload(input(), csv())
    expect(await screen.findByRole('status')).toBeInTheDocument()
  })

  it('usa mensagem genérica em falha de rede ou resposta sem JSON', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    render(<UploadCard />)
    await userEvent.upload(input(), csv())
    expect(await screen.findByRole('alert')).toHaveTextContent('Erro ao enviar arquivo')
  })

  it('ignora novo arquivo durante um envio', async () => {
    fetchMock.mockReturnValue(new Promise(() => {}))
    render(<UploadCard />)
    fireEvent.drop(dropArea(), { dataTransfer: { files: [csv()] } })
    await screen.findByText('Enviando arquivo...')
    fireEvent.drop(dropArea(), { dataTransfer: { files: [csv('outro.csv')] } })

    expect(fetchMock).toHaveBeenCalledTimes(1)
  })
})
