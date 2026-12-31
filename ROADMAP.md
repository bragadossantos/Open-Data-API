# Roadmap e Notas para Futuras Versões

Este documento regista ideias, avaliações e notas para próximas versões da **Angola Open Data API**.

> **Princípio orientador:** cada dado deve indicar claramente a sua origem. Dados legais/oficiais citam o diploma do *Diário da República* ou entidade reguladora; dados colaborativos ou de fontes abertas (ex.: OpenStreetMap) devem ter a fonte e a licença explicitamente marcadas para não se misturarem com dados oficiais.

---

## Em análise

### Bairros, localidades e coordenadas (para formulários e entregas)

- **Sugestão:** adicionar bairros e localidades dentro dos municípios, com coordenadas (`latitude`, `longitude`), combinando OpenStreetMap (OSM) e contribuições da comunidade.
- **Avaliação:** **alto valor prático** (é uma das maiores lacunas em formulários de morada, e-commerce e entregas em Angola).
- **Cuidados técnicos e legais:**
  1. **Não misturar origem oficial com colaborativa:** distinguir explicitamente `source.type` (`official` vs `openstreetmap` vs `community`) e `source.license`.
  2. **Licença do OpenStreetMap (ODbL):** exige atribuição (*© OpenStreetMap contributors*) e regras de *share-alike* para bases derivadas. Deve ficar documentado em `data/` e nas respostas da API.
  3. **Cobertura e qualidade desigual:** Luanda, Benguela, Huambo e Lobito têm melhor cobertura no OSM; municípios do interior podem ter poucos bairros ou nomes duplicados/desactualizados.
  4. **Ligação à Lei n.º 8/25:** associar cada localidade ao `municipality_code` (e `commune_code` quando possível) sem quebrar a hierarquia oficial.
  5. **Processo de validação:** contribuições da comunidade devem exigir fonte ou coordenadas verificáveis no PR para evitar lixo ou duplicações.
- **Estratégia recomendada (por fases):**
  - **Fase 1 (piloto):** começar por 1–2 províncias/municípios com boa cobertura (ex.: Luanda) usando um export/script reprodutível do OSM.
  - **Fase 2:** expor rotas `/v1/localities` (ou `/v1/municipalities/{code}/localities`) com filtros por `municipality`, `province`, `q` e campos `latitude`, `longitude`, `source`.
  - **Fase 3:** expandir progressivamente a mais municípios e aceitar PRs da comunidade com template de validação próprio.

---

## Outros conjuntos de dados candidatos

### Baixa manutenção (fáceis de manter)
- **Códigos de identificação de Angola:** ISO 3166-1 (`AO` / `AGO` / `024`), ISO 3166-2 por província, moeda (`AOA` / `Kz` / `973`), fuso horário (`Africa/Luanda`, `UTC+1`).
- **Matrículas automóveis:** siglas provinciais das chapas de matrícula.
- **Aeroportos (IATA / ICAO):** código, nome, província/município e coordenadas (ex.: `LAD`/`FNLU`, `NBJ`/`FNBJ`, `SDD`/`FNUB`).

### Alto uso (mas exigem actualização periódica)
- **Salário mínimo nacional** e histórico de actualizações (Decretos Presidenciais).
- **Fiscalidade e trabalho:** escalões do **IRT**, taxas de **Segurança Social (INSS)** e **IVA** (AGT / *Diário da República*).
- **Instituições de ensino superior** reconhecidas (MESCTI).
- **Hospitais públicos de referência** por província (MINSA).

### Fora do âmbito por enquanto
- **Taxas de câmbio:** só entrará quando existir fonte oficial pública estável e automatizável.
- **Feriados anteriores a 2019 e feriados locais / tolerâncias de ponto pontuais.**

---

## Melhorias técnicas previstas

- **Cache HTTP:** cabeçalhos `Cache-Control` / `ETag` nas rotas de leitura de dados estáticos (divisão administrativa, feriados, bancos e prefixos).
- **Rate limiting** na camada de proxy/CDN caso o tráfego público cresça significativamente.
- **CI remoto:** reactivar o check `verificar` no GitHub Actions assim que a facturação da conta estiver regularizada.
- **Estabilização `v1.0.0`:** congelar o contrato em inglês criado na `v0.3.0` após um período de feedback real da comunidade.
