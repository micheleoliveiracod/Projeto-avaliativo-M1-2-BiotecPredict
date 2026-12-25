# UploadCard

Envio de um arquivo CSV por clique, teclado ou arrastar e soltar. O envio começa assim que o arquivo é escolhido.

## Uso

```tsx
import UploadCard from '../../components/UploadCard/UploadCard'

<UploadCard onUploadSuccess={({ id, rows_discarded }) => console.log(id, rows_discarded)} />
```

| Prop | Tipo | Descrição |
|---|---|---|
| `onUploadSuccess` | `(result: UploadResult) => void` | Opcional. Recebe `id`, `rows_read` e `rows_discarded` |

## Validação no navegador

- Extensão `.csv`
- Tamanho máximo de 10 MB, o mesmo limite do nginx e da API

## Envio

`POST /api/v1/upload`, em `multipart/form-data`, campo `file`, com tempo limite de 60 segundos.

| Situação | Mensagem |
|---|---|
| Sucesso | ID do lote e, se houver, quantas leituras foram descartadas |
| Erro da API | O texto de `detail` da resposta |
| Tempo esgotado ou falha de rede | Mensagem genérica, com nova tentativa permitida |

## Testes

```bash
npx vitest run src/components/UploadCard
```
