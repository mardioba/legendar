import os
import whisper
import subprocess

# Caminho da pasta com os vídeos .mp4
diretorio = "/media/mardio/Backup/Videos_unidos/07-08-2025"

# Carrega o modelo Whisper (use "small" ou "medium" se quiser mais precisão)
modelo = whisper.load_model("base")

# Função para formatar o tempo para o padrão SRT
def formatar_tempo(segundos):
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    segundos_int = int(segundos % 60)
    milissegundos = int((segundos - int(segundos)) * 1000)
    return f"{horas:02}:{minutos:02}:{segundos_int:02},{milissegundos:03}"

# Itera sobre os arquivos do diretório
for arquivo in os.listdir(diretorio):
    if arquivo.endswith(".mp4"):
        caminho_video = os.path.join(diretorio, arquivo)
        nome_base = os.path.splitext(arquivo)[0]
        caminho_srt = os.path.join(diretorio, f"{nome_base}.srt")
        if not os.path.exists(os.path.join(diretorio, "legendados")):
            os.makedirs(os.path.join(diretorio, "legendados"))
        caminho_saida = os.path.join(diretorio, f"legendados/{nome_base}_legendado.mp4")

        print(f"\nTranscrevendo: {arquivo}")
        resultado = modelo.transcribe(caminho_video, fp16=False)

        # Gera o arquivo .srt manualmente
        with open(caminho_srt, "w", encoding="utf-8") as f:
            for i, segmento in enumerate(resultado["segments"], start=1):
                inicio = formatar_tempo(segmento["start"])
                fim = formatar_tempo(segmento["end"])
                texto = segmento["text"].strip()
                f.write(f"{i}\n{inicio} --> {fim}\n{texto}\n\n")

        print(f"Legenda criada: {caminho_srt}")

        # Queima a legenda no vídeo (estilo com cor e tamanho)
        print(f"Adicionando legenda ao vídeo...")
        comando_ffmpeg = [
            "ffmpeg",
            "-y",  # sobrescreve se já existir
            "-i", caminho_video,
            "-vf", f"subtitles='{caminho_srt}':force_style='Fontsize=28,PrimaryColour=&H00FFFF&'",
            "-c:a", "copy",
            caminho_saida
        ]
        subprocess.run(comando_ffmpeg)

        print(f"Vídeo legendado salvo em: {caminho_saida}")

print("\n✅ Todos os vídeos foram processados com sucesso.")
