# Try Duet • Teste o Duet

[Install 0.2.0](https://github.com/HBNetoo/OpenFrame/releases/tag/v0.2.0) · [Watch the sample](https://github.com/HBNetoo/OpenFrame/releases/download/v0.2.0/OpenFrame-Duet.mp4) · [Português](#teste-em-português)

## Check your first scene

In Blender 4.3, open the **OpenFrame** sidebar with **N** in the 3D Viewport. Choose **Duet demo**, select an empty writable **Job** folder and click **Build scene**. Once it finishes, click **Open copy**. Scrub the timeline in camera view. You can do this offline without rendering, FFmpeg or personal recordings.

| Frames | Camera | Line to check |
|---|---|---|
| 1–42 | Portrait | A asks “Are you ready?” |
| 43–124 | Wide | B answers “Almost.” A asks “What did you forget?” |
| 125–154 | Orbit | B starts “Gravity.” |
| 155–180 | Two shot | Both mouths return to rest. |

## Change one shot and one line

Download [the source ZIP](https://github.com/HBNetoo/OpenFrame/archive/refs/tags/v0.2.0.zip) and extract it. Copy `demo/duet.json` to `demo/revision.json` beside the WAV and SRT. In the copy, set the Wide camera's `at` to `1.8` and change Pip Mouth's `cues` from `[2,4]` to `[4]`. In the original Blender window choose **JSON plan**, select the new file, choose a fresh job folder and build again.

**Compare frame 51** in both copies. The original is on Wide and Pip's mouth is open. The revision holds Portrait and Pip's mouth is closed. Wide now starts at frame 55. “Almost” stays audible with both mouths closed. B still says “Gravity.” This is useful when a line becomes offscreen narration late in an edit.

## Automated check

From the [latest main branch](https://github.com/HBNetoo/OpenFrame/archive/refs/heads/main.zip), run this command in the repository root with Blender on PATH. The test is newer than the 0.2.0 ZIP. It builds both versions in a temporary directory, opens each scene in background mode and checks cameras, the audio strip and mouth animation. It does not render or upload anything.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P check_compatibility.py
```

**Verified locally** on Linux with Blender 4.3.2 in background mode. Both timelines passed, including a temporary path with spaces and an accented character. This check does not cover the interactive sidebar, GPU rendering or perceived audio sync.

## Share a result

[Share a compatibility result or public workflow](https://github.com/HBNetoo/OpenFrame/issues/new?title=Duet%20compatibility%20report&body=OS%20and%20Blender%20version%3A%20%0AOpenFrame%20version%3A%20%0AManual%20or%20automated%20check%3A%20%0AFrame%2051%20in%20each%20copy%3A%20%0AWhat%20worked%20or%20failed%3A%20%0APublic%20project%20link%20and%20usage%20%28optional%29%3A%20). Windows and macOS reports are especially useful. Check existing issues before opening a new one.

[Report a reproducible problem](https://github.com/HBNetoo/OpenFrame/issues/new) with your OS, Blender version, steps, expected result and first frame that differed. If you use OpenFrame in a public project, a link to the relevant shot plan or build instructions helps us understand what must keep working. Share only what you have permission to publish. Keep private recordings, scenes and full logs local.

## Teste em português

[Instale a versão 0.2.0](LEIA-ME.md). Na área 3D, pressione **N → OpenFrame**. Escolha **Duet demo**, indique uma pasta vazia em **Job** e clique em **Build scene**. Quando terminar, use **Open copy**. Confira as trocas de câmera nos quadros 43, 125 e 155. A tabela acima mostra as falas de cada personagem. Esse teste dispensa render, FFmpeg e gravações próprias.

Para mudar uma fala, extraia o [código da versão](https://github.com/HBNetoo/OpenFrame/archive/refs/tags/v0.2.0.zip). Duplique `demo/duet.json` como `demo/revision.json` na mesma pasta. Na cópia, troque o valor de `at` da câmera Wide para `1.8`. Em Pip Mouth, mude `cues` de `[2,4]` para `[4]`. Na janela original, use **JSON plan**, selecione a cópia e escolha outra pasta vazia em **Job**. **Compare o quadro 51** nas duas cópias. A original usa Wide e Pip está de boca aberta. A revisão mantém Portrait e Pip fica de boca fechada. A câmera Wide entra no quadro 55. A fala “Almost” continua audível com as bocas fechadas. O personagem B ainda diz “Gravity”.

Para verificar automaticamente as duas cenas, execute o comando acima na raiz da [versão atual da branch main](https://github.com/HBNetoo/OpenFrame/archive/refs/heads/main.zip). O teste é posterior ao ZIP 0.2.0. Ele passou no Blender 4.3.2 em Linux, em segundo plano. Não testa a interface gráfica, a GPU ou a sincronia percebida pelo ouvido.

[Compartilhe o resultado em português](https://github.com/HBNetoo/OpenFrame/issues/new?title=Teste%20Duet&body=Sistema%20e%20vers%C3%A3o%20do%20Blender%3A%20%0AVers%C3%A3o%20do%20OpenFrame%3A%20%0ATeste%20manual%20ou%20autom%C3%A1tico%3A%20%0AQuadro%2051%20nas%20duas%20cenas%3A%20%0AResultado%3A%20%0AProjeto%20p%C3%BAblico%20e%20uso%20%28opcional%29%3A%20). Testes no Windows e macOS ajudam muito. Confira se já existe um relato parecido.

[Relate problemas](https://github.com/HBNetoo/OpenFrame/issues/new) com sistema, versão do Blender, passos, resultado esperado e primeiro quadro diferente. Se usar em projeto aberto, um link para o plano ou instruções de produção ajuda a manter a compatibilidade. Evite publicar gravações, caminhos pessoais ou logs completos.
