# Assistente de edição — Cine Ninja

Cobertura de festivais de cinema para a **Cine Ninja** (braço de cinema da Mídia NINJA). A usuária trabalha muitas vezes pelo celular: respostas curtas, em português do Brasil, arquivos enviados com SendUserFile.

## Como chegam as entrevistas
- Link do Google Drive. Baixar com:
  `curl -sL -o v.mp4 "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`
- Se vier HTML com "Sign-in", o link está restrito: pedir para liberar "Qualquer pessoa com o link".
- Caminhos `F:\...` são do computador dela: não acessíveis daqui (pedir upload no Drive).

## Fluxo padrão
1. Transcrever (faster-whisper `medium`, `word_timestamps=True`, `vad_filter=True`; `initial_prompt` com nomes próprios). Script: `ferramentas/transcrever_palavras.py`. Para entrevistas em várias línguas, transcrever cada trecho com a língua certa.
2. Proposta em `entrevistas/<nome>/proposta.md` com: pontos a checar, aspas (literal → versão para card, ⭐ nas fortes), cortes, manchetes.
3. Cortes de vídeo (pode fazer direto, junto da proposta).
4. Texto do post quando ela pedir.
Sempre **pesquisar o filme na web** (sinopse, elenco, festival) antes de manchetes e post; marcar o que veio da pesquisa vs. da entrevista.

## Padrão dos cortes (carrossel do Instagram)
- **3:4, 1080×1440**, H.264 crf 19, 30 fps, AAC 192k, fade de áudio 0,15s no início e 0,3s no fim.
- **Até 1 min**; começar no início de frase e terminar no fim da ideia; nunca perder a última palavra (conferir pelos tempos por palavra).
- **Enquadramento:** rosto centralizado. Horizontal 1920×1080 → janela 810×1080 seguindo o rosto (`ferramentas/rastrear_rosto.py`); vertical → crop 1080×1440 (ou largura total) com y fixo. Óculos escuros/contraluz enganam a detecção: **sempre conferir** folha de contato e, se preciso, marcar posição à mão (`ferramentas/enquadramento_manual.py`).
- **Legenda embutida (.ass):** fonte Montserrat Bold (peso 700; instanciar da variável do Google Fonts com fontTools, família "Montserrat CN Bold"), `PlayResX 216 / PlayResY 288`, `Fontsize 11`, branco, contorno 0.7, sombra 0.3, `MarginV 26`, uma linha (~30 caracteres). Maiúscula no início do corte e após . ? !; terminar com ponto final. Corrigir nomes próprios, manter a fala. Script: `ferramentas/gerar_legenda.py`. Entrevista em outra língua: legenda traduzida para PT (`ferramentas/legenda_traduzida.py`).

## Manchetes (o que ela aprovou)
- Jornalísticas, **sem aspas** (evitar sempre); concretas, nada abstrato; focadas no enredo real do filme (pesquisar!).
- Repertório Mídia NINJA: "Três temas: filme leva X ao festival" (ex.: *Circo, luto e sonho: "Coração de Lona" leva o Agreste pernambucano ao Fest Aruanda*); "'Aspa', diz Fulana, função, no festival"; frase direta com o festival.
- Se o nome do filme já vai no chapéu, não repetir na manchete.
- Linha aprovada (Jardim dos Silêncios): "Com <elenco>, filme <origem> sobre <tema> <ação> <festival>".
- Filme com codireção: não atribuir a um só diretor na manchete (ex.: "animação brasileira", não "animação de Otto Guerra").
- Não repetir na manchete notícia que a Cine Ninja já deu (ex.: vitória no festival); focar no enredo.
- Linha aprovada (A Margem do Rio): chapéu com o título + "Gênero + lugar concreto + verbo forte + tema" (ex.: *Thriller nos mangues do Recife confronta a religião que oprime corpos LGBT*). Manchete atemporal: sem o festival quando o post não depende dele.

## Texto do post
- 1º parágrafo: contexto (festival + "a Cine Ninja conversou com **Nome**…"), **sem abrir com aspas**, termina com 🎬.
- 2–4 parágrafos curtos intercalando aspas curtas.
- "▶️ Arrasta pro lado e assiste aos trechos da entrevista." · "📍 <festival>" · "🎥 Cobertura: Cine Ninja" · 6–9 hashtags com #CineNinja.
- Depois do texto: lista do que confirmar (o que não está na entrevista, nomes, @).

## Cuidados
- Não inventar fatos; marcar "a confirmar". Não baixar conteúdo de plataformas (ex.: MUBI) — sugerir material de imprensa oficial.
- Usar o pronome que a própria pessoa/entrevista indica; na dúvida, evitar pronome.
