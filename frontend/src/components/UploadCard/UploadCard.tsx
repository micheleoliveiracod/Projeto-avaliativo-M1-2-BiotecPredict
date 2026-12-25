import React, { useRef, useState } from 'react'
import './UploadCard.css'

/** Envio de um CSV por clique ou arrastar e soltar. */

export interface UploadResult {
  id: number
  rows_read: number
  rows_discarded: number
}

interface UploadCardProps {
  onUploadSuccess?: (result: UploadResult) => void
}

interface Feedback {
  type: 'success' | 'error'
  message: string
}

const MAX_SIZE = 10 * 1024 * 1024
const TIMEOUT_MS = 60000
const GENERIC_ERROR = 'Erro ao enviar arquivo. Tente novamente.'

const validateFile = (file: File): string | null => {
  if (!file.name.toLowerCase().endsWith('.csv')) return 'Por favor, selecione um arquivo CSV válido (.csv)'
  if (file.size > MAX_SIZE) return 'O arquivo é muito grande. Tamanho máximo: 10MB'
  return null
}

const uploadFile = async (file: File): Promise<UploadResult> => {
  const body = new FormData()
  body.append('file', file)

  let response: Response
  try {
    response = await fetch('/api/v1/upload', { method: 'POST', body, signal: AbortSignal.timeout(TIMEOUT_MS) })
  } catch (error) {
    const timedOut = error instanceof DOMException && error.name === 'TimeoutError'
    throw new Error(timedOut ? 'Tempo limite excedido. Arquivo muito grande?' : GENERIC_ERROR)
  }

  const data = await response.json().catch(() => null)
  if (!response.ok || !data) throw new Error(typeof data?.detail === 'string' ? data.detail : GENERIC_ERROR)
  return data
}

const successMessage = ({ id, rows_read, rows_discarded }: UploadResult): string => {
  const message = `Arquivo enviado com sucesso! ID do batch: ${id}`
  if (rows_discarded === 0) return message
  return `${message}. ${rows_discarded} de ${rows_read} leituras foram descartadas por estarem fora do limite físico dos sensores.`
}

const UploadCard: React.FC<UploadCardProps> = ({ onUploadSuccess }) => {
  const [isDragging, setIsDragging] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [feedback, setFeedback] = useState<Feedback | null>(null)
  const [fileName, setFileName] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFile = async (file?: File) => {
    if (!file || isLoading) return

    setFileName(file.name)
    const validationError = validateFile(file)
    if (validationError) {
      setFeedback({ type: 'error', message: validationError })
      return
    }

    setIsLoading(true)
    setFeedback(null)
    try {
      const result = await uploadFile(file)
      setFeedback({ type: 'success', message: successMessage(result) })
      onUploadSuccess?.(result)
    } catch (error) {
      setFeedback({ type: 'error', message: error instanceof Error ? error.message : GENERIC_ERROR })
    } finally {
      setIsLoading(false)
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.currentTarget.files?.[0]
    e.currentTarget.value = '' // permite reenviar o mesmo arquivo
    handleFile(file)
  }

  const openFileBrowser = () => fileInputRef.current?.click()

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      openFileBrowser()
    }
  }

  return (
    <div className="upload-card-container">
      <div className="upload-card">
        <div
          className={`upload-area ${isDragging ? 'dragging' : ''} ${isLoading ? 'loading' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={openFileBrowser}
          role="button"
          tabIndex={0}
          aria-disabled={isLoading}
          onKeyDown={handleKeyDown}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv"
            onChange={handleInputChange}
            onClick={(e) => e.stopPropagation()}
            disabled={isLoading}
            style={{ display: 'none' }}
            aria-label="Selecionar arquivo CSV"
          />

          {isLoading ? (
            <div className="upload-loading">
              <div className="spinner"></div>
              <p>Enviando arquivo...</p>
            </div>
          ) : (
            <div className="upload-content">
              <svg
                className="upload-icon"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                />
              </svg>
              <h3 className="upload-title">Arraste seu arquivo CSV aqui</h3>
              <p className="upload-subtitle">ou clique para selecionar</p>
              <p className="upload-hint">Máximo 10MB • Formato: .csv</p>
            </div>
          )}
        </div>

        {fileName && !isLoading && (
          <div className="selected-file">
            <svg
              className="file-icon"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
            <span className="file-name">{fileName}</span>
          </div>
        )}

        {feedback && (
          <div className={`feedback feedback-${feedback.type}`} role={feedback.type === 'error' ? 'alert' : 'status'}>
            <div className="feedback-content">
              {feedback.type === 'success' ? (
                <svg
                  className="feedback-icon"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              ) : (
                <svg
                  className="feedback-icon"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 8v4m0 4v.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              )}
              <p className="feedback-message">{feedback.message}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default UploadCard
