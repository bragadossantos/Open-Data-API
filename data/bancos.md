# Bancos comerciais e códigos IBAN

Fonte principal: **Banco Nacional de Angola (BNA)** — lista de instituições financeiras bancárias autorizadas (<https://www.bna.ao>) e **Aviso n.º 06/2015** (estrutura do IBAN em Angola).

## Estrutura do IBAN angolano

O IBAN em Angola tem exactamente **25 caracteres**:

| Posições | Tamanho | Conteúdo |
| --- | --- | --- |
| 1–2 | 2 letras | Código do país (`AO`) |
| 3–4 | 2 dígitos | Dígitos de controlo ISO 7064 Mod 97-10 (tipicamente `06`) |
| 5–8 | 4 dígitos | Código do banco atribuído pelo BNA |
| 9–12 | 4 dígitos | Código do balcão/agência |
| 13–25 | 13 dígitos | Número da conta |

## Notas

- `swift` fica em branco quando o código SWIFT/BIC não foi confirmado directamente numa fonte fiável.
- Instituições em liquidação voluntária não são incluídas como bancos comerciais activos.
