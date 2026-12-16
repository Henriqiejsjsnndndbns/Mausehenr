# Controle Web para Mouse e Teclado

Ferramenta adicional dentro do repositório Mausehenr. Não substitui nem altera o `run.py` antigo.

## Instalar e executar no Kali Linux

No terminal do notebook, execute:

```bash
sudo apt update
sudo apt install -y git python3
git clone https://github.com/Henriqiejsjsnndndbns/Mausehenr.git
cd Mausehenr/controle-web
python3 mouse_web_kali.py
```

Se `xdotool` estiver ausente, o programa pedirá autorização para instalá-lo com `sudo apt-get`.

Depois, abra no navegador do celular o endereço completo exibido no terminal. Celular e notebook precisam estar conectados à mesma rede Wi-Fi.

## Controles

- Arraste o dedo na área grande para mover o ponteiro.
- Use os botões para clique esquerdo, direito, meio e duplo clique.
- Use os botões de rolagem para subir e descer.
- Para digitar, primeiro clique no notebook no campo de destino.
- No celular, ative **Digitação em tempo real** e digite no campo. Também é possível usar **Enviar texto**.

## Requisitos e segurança

- Kali Linux com ambiente gráfico X11 e variável `DISPLAY` definida. Wayland não é suportado nesta versão.
- Python 3 e `xdotool`.
- O servidor usa a porta 8765 por padrão e escuta na rede local.
- O caminho do endereço contém um token aleatório. Não compartilhe o link.
- Não faça encaminhamento de porta no roteador nem exponha o servidor à internet.
- Pressione Ctrl+C no terminal para encerrar o servidor.
