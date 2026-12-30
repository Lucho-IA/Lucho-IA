# Dados

- `tabela-precos-exemplo.pdf.b64` — PDF de exemplo do case (tabela fictícia da "Oficina Modelo Móveis", dados inventados), codificado em base64 porque o envio automatizado ao GitHub aceita apenas arquivos de texto. Para recuperar o PDF:
  ```bash
  base64 -d tabela-precos-exemplo.pdf.b64 > tabela-precos-exemplo.pdf
  ```
- `pagina-5-ocr.txt` — transcrição OCR/visão da página 5 escaneada, conferida visualmente. Em produção, gerada por Tesseract ou modelo de visão.
