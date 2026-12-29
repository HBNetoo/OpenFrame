# OpenFrame • Guia em português

**Teste uma edição sem renderizar.** [Compare o quadro 51 em duas versões do Duet](https://github.com/HBNetoo/OpenFrame/blob/main/TRY-DUET.md#teste-em-português). Mantenha o áudio, mude o corte de câmera e transforme uma fala em narração. O guia inclui um formulário para relatar seu resultado em português.

## Instalar o complemento 0.2.0

1. Baixe [OpenFrame-0.2.0-Blender.zip](https://github.com/HBNetoo/OpenFrame/releases/download/v0.2.0/OpenFrame-0.2.0-Blender.zip) e mantenha o arquivo fechado. No Blender 4.3, abra **Edit → Preferences → Add-ons**, escolha **Install from Disk…** no menu, selecione o ZIP e ative o OpenFrame.
2. Na janela 3D, pressione **N** e abra **OpenFrame**. Deixe **Duet demo**, escolha uma pasta vazia em **Job** e clique em **Build scene**. Aguarde e use **Open copy** para abrir a cópia editável dos dois robôs em outra janela.
3. Para gerar os vídeos, use **Resume** na janela original com as mesmas configurações. Para um projeto novo, você pode clicar direto em **Render**. Instale FFmpeg com libx264, AAC e libass no PATH e reinicie o Blender antes de exportar. A pasta `output` terá a cena, o MP4 limpo e, com SRT, a versão legendada.
4. Use **Pause after frame** para pausar após o quadro atual e **Resume** para continuar. Mantenha o Blender aberto durante o processamento. Se o programa fechar inesperadamente, confira `render.log` e só remova `.openframe-lock` depois de confirmar que o processo terminou.

**Preview** usa 30% da resolução, 6 amostras e luz direta. **Final** usa 100%, 16 amostras, 4 reflexões máximas e redução de ruído. **Custom** permite ajustar esses valores. Use uma pasta nova se mudar os arquivos ou as configurações.

### Usar seus personagens

Em **Saved scene**, selecione um .blend de confiança, salvo com câmera ativa. Informe o WAV mono PCM de 16 bits, o nome exato do objeto da boca, o eixo local de escala e o ganho. Para duas vozes, marque **Second speaker**, informe a outra boca e escolha um SRT em UTF-8. Clique em **Read cues** e marque **A**, **B** ou **Off** (narração) em cada fala. A abertura da boca segue a intensidade da voz. Sem SRT, uma única boca segue a faixa toda. Use **JSON plan** para personalizar os cortes e movimentos.

Os testes de instalação e renderização foram feitos em segundo plano no Blender 4.3.2 com Linux e CPU. A interface gráfica, o Windows e o OptiX ainda precisam de teste manual.

## Exemplo solo pelo código-fonte

1. Extraia a pasta inteira para um local gravável. Se recebeu a cena pronta na pasta Exemplo, abra Exemplo/scene.blend. Mantenha dialogue.wav ao lado dela.
2. Pressione Espaço para ver o movimento. A prévia sólida simplifica luz e material. Use o zero do teclado numérico para a câmera e F12 para renderizar um quadro.
3. Para reconstruir a cena, abra Demo-Windows.bat. O script usa o Blender local e cria uma nova pasta em build. Se o programa estiver fora do PATH e de Program Files, veja os comandos no README.
4. Para obter MP4, instale FFmpeg com libx264, AAC e libass no PATH. Use Render-Windows.bat para uma prévia em CPU. O comando gera a versão limpa e a legendada em build/scene-preview. Ele também aceita um JSON arrastado para o atalho.

O teste é um robô de 5,4 segundos. O personagem é construído por código e tem uma fala sintética de demonstração. A prévia de 324 × 576 usa 6 amostras e luz direta. A cena pronta está configurada em 1080 × 1920, 16 amostras, 4 reflexões máximas no total e CPU. Verifique o denoiser disponível no seu Blender antes de ativá-lo. Os testes desta versão foram feitos no Linux com Blender 4.3.2. Os atalhos Windows e a aceleração OptiX precisam de validação no seu computador.

## Transformar em ferramenta do seu canal

Faça uma cópia de demo/scene.json. Os caminhos são relativos ao novo JSON. Para importar seu cenário, inclua o campo `"blend": "minha-base.blend"` dentro das chaves principais. Use uma cópia de confiança com os objetos nomeados. O arquivo base permanece intacto. Se usar outra cena, retire os controles do robô e substitua pelos seus.

- **shots** indica quando usar cada câmera já existente. Sem essa lista, vale a câmera da cena base. A primeira troca deve começar no instante zero.
- **tracks** anima objetos em posição, escala e rotação Euler. Cada par em keys indica segundos e valor absoluto. Para graus, use rotation_degrees.
- **mouths** indica o objeto da boca, o eixo de escala que abre a boca, o ganho e os números de ordem das falas do SRT. O primeiro bloco é 1. Use só os blocos de diálogo do personagem. Se omitir cues, toda a narração movimentará essa boca.
- **audio** aceita WAV mono PCM de 16 bits ou MP3 via FFmpeg. A duração declarada deve acompanhar o áudio, com diferença máxima aproximada de um quadro. Para vozes sobrepostas ou música, prefira a voz isolada. O MP4 utiliza somente essa faixa.
- **captions** aponta para um SRT em UTF-8. Cada bloco cria um marcador no Blender. O texto aparece no MP4 legendado. Confira cortes de linha e posição das letras antes de publicar.

Exemplo de lote no terminal, com Python e Blender no PATH, usando dois planos seus e duas pastas de saída independentes.

```sh
python run.py episodio01.json episodio02.json -o build/temporada --render --scale 100 --samples 16 --bounces 4 --optix --denoise
```

Teste OptiX e redução de ruído em um trecho curto antes de usar o lote. Caso falte suporte, tire os dois últimos parâmetros. Repita com `--resume` para continuar um trabalho interrompido. Se mudou a cena ou os arquivos de entrada, escolha outra pasta de saída. Evite executar dois processos na mesma pasta. A opção --resume reaproveita os PNGs já finalizados.

A economia de uso de IA vem de repetir operações locais. O trabalho criativo de construir cenários, escolher expressões, ajustar contato entre objetos e revisar a montagem continua necessário. Este projeto não acessa Claude ou ChatGPT.

## Antes de compartilhar

Para distribuir apenas o código, use a pasta OpenFrame. O código e a geometria do exemplo usam a licença GPL-3.0-or-later. Confira os direitos sobre qualquer material que você adicionar. Mantenha as pastas de produção, as vozes particulares e os arquivos .blend fora do repositório público. O projeto é independente e está em fase experimental.
