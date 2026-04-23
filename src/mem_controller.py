import ctypes
from ctypes import wintypes


def alterar_valor_mem(pid, endereco_hex, novo_valor, tipo_byte=4):
    if isinstance(endereco_hex, str):
        endereco_final = int(endereco_hex, 16)
    else:
        endereco_final = endereco_hex

    # 1. Configurações básicas
    PROCESS_ALL_ACCESS = 0x1F0FFF
    kernel32 = ctypes.windll.kernel32

    # 2. ESSA É A PARTE MAIS IMPORTANTE: Configurar os tipos de dados para 64 bits
    # O segundo argumento (lpBaseAddress) precisa ser c_void_p para aceitar endereços longos
    kernel32.WriteProcessMemory.argtypes = [
        wintypes.HANDLE,  # hProcess
        ctypes.c_void_p,  # lpBaseAddress (AQUI aceita o seu 0x1953D512350)
        ctypes.c_void_p,  # lpBuffer
        ctypes.c_size_t,  # nSize
        ctypes.POINTER(ctypes.c_size_t)  # lpNumberOfBytesWritten
    ]

    if tipo_byte == 2:
        novo_valor = ctypes.c_int16(novo_valor)
    else:
        novo_valor = ctypes.c_int(novo_valor)

    # 4. Abre o processo para ganhar permissão de escrita
    processo = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)

    if processo:
        # 5. Escreve na memória do outro programa
        kernel32.WriteProcessMemory(
            processo,
            endereco_final,
            ctypes.byref(novo_valor),
            ctypes.sizeof(novo_valor),
            None
        )

        kernel32.CloseHandle(processo)
        #print("Valor alterado com sucesso!")
    else:
        print("Não foi possível abrir o processo. Rode como Administrador!")

def ler_valor_mem(pid, endereco_hex, tipo_bytes=4):
    if isinstance(endereco_hex, str):
        endereco_final = int(endereco_hex, 16)
    else:
        endereco_final = endereco_hex

    # 1. Permissão apenas para leitura
    # Por que usar 0x0010 e não o 0x1F0FFF(All Access):
    # Segurança: Se você só quer ler, não precisa de permissão para deletar o processo
    # ou mudar configurações crítica
    PROCESS_VM_READ = 0x0010
    kernel32 = ctypes.windll.kernel32

    # 2. Configura a função de LEITURA para aceitar 64 bits
    kernel32.ReadProcessMemory.argtypes = [
        wintypes.HANDLE,  # hProcess
        ctypes.c_uint64,  # lpBaseAddress (Seu endereço HEX) em 64 bits
        ctypes.c_void_p,  # lpBuffer (Onde o valor vai cair)
        ctypes.c_size_t,  # nSize
        ctypes.POINTER(ctypes.c_size_t)
    ]

    # 3. Abre o processo
    processo = kernel32.OpenProcess(PROCESS_VM_READ, False, pid)

    if processo:
        # Cria a variável que vai "receber" o valor lido
        if tipo_bytes == 4:
            valor_lido = ctypes.c_int()
        elif tipo_bytes == 1:
            valor_lido = ctypes.c_ubyte()
        elif tipo_bytes == 2:
            valor_lido = ctypes.c_uint16()
        else:
            raise Exception(f'Erro, a quantidade de bytes "{tipo_bytes}" do valor a ser '
                            f'retornado não é válida!')

        sucesso = kernel32.ReadProcessMemory(
            processo,
            endereco_final,
            ctypes.byref(valor_lido),
            ctypes.sizeof(valor_lido),
            None
        )

        if not sucesso:
            erro = kernel32.GetLastError()
            raise Exception(f"Erro na leitura! Código do Windows: {erro}")

        kernel32.CloseHandle(processo)
        return valor_lido.value
    else:
        raise Exception("Erro: Não foi possível abrir o processo. Rode como Administrador!")


def pegar_endereco_atualizado(base_atual_str, descricao_endereco):
    import json

    with open('./configs/enderecos.json', 'r') as f:
        dados = json.load(f)

    # 1. Converte tudo para Inteiro para poder fazer conta
    base_antiga = int(dados['enderecos']['endereco_base_ppsspp'], 16)
    base_atual = base_atual_str

    # 2. Calcula a DIFERENÇA (O quanto a memória "andou")
    delta = base_atual - base_antiga

    endereco_atual = hex(int(dados['enderecos'][f'{descricao_endereco}'], 16) + delta)


    return endereco_atual

user32 = ctypes.windll.user32
def enviar_f4_instancia(pid):
    WPARAM = wintypes.WPARAM
    LPARAM = wintypes.LPARAM

    # Constantes do Windows para mensagens de teclado
    WM_KEYDOWN = 0x0100
    WM_KEYUP = 0x0101
    VK_F4 = 0x73  # Código da tecla F4

    # Função auxiliar para achar a janela pelo PID
    def find_window_by_pid(pid):
        hwnd = None

        def callback(h, p):
            nonlocal hwnd
            lpdw_pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(h, ctypes.byref(lpdw_pid))
            if lpdw_pid.value == pid and user32.IsWindowVisible(h):
                hwnd = h
                return False  # Para a busca
            return True

        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(callback), 0)
        return hwnd

    hwnd = find_window_by_pid(pid)

    if hwnd:
        # Envia "Tecla Pressionada" e depois "Tecla Solta"
        user32.PostMessageW(hwnd, WM_KEYDOWN, VK_F4, 0)
        user32.PostMessageW(hwnd, WM_KEYUP, VK_F4, 0)
        print(f"F4 enviado para a instância PID: {pid}")
    else:
        print(f"Janela da instância {pid} não encontrada.")


def salvar_estado_inicial(pid, base_ppsspp):
    kernel32 = ctypes.windll.kernel32

    # ONDE COMEÇA: Agora 128 MB
    OFFSET_PSP_RAM = 0x8000000

    TAMANHO_PSP_RAM = 0x2000000


    # Endereço real de início da memória do jogo
    endereco_alvo = base_ppsspp + OFFSET_PSP_RAM

    processo = kernel32.OpenProcess(0x10, False, pid)  # PROCESS_VM_READ
    buffer = ctypes.create_string_buffer(TAMANHO_PSP_RAM)
    bytes_lidos = ctypes.c_size_t()

    print(f"Lendo 32MB a partir de {hex(endereco_alvo)}...")

    if kernel32.ReadProcessMemory(processo, ctypes.c_void_p(endereco_alvo), buffer, TAMANHO_PSP_RAM,
                                  ctypes.byref(bytes_lidos)):
        with open("reset_state.bin", "wb") as f:
            f.write(buffer.raw)
        print("Arquivo 'reset_state.bin' gerado com sucesso!")
    else:
        print(f"Erro ao ler memória: {kernel32.GetLastError()}")

    kernel32.CloseHandle(processo)


def restaurar_estado_instancia(pid, base_atual_instancia):
    # Carregue o arquivo para a RAM do Python uma única vez no início do seu script principal
    with open("reset_state.bin", "rb") as f:
        DADOS_RESET_GLOBAL = f.read()

    kernel32 = ctypes.windll.kernel32

    """Restaura o jogo instantaneamente para a largada usando a base desta instância."""
    offset_psp_ram = 0x8000000
    endereco_alvo = base_atual_instancia + offset_psp_ram

    processo = kernel32.OpenProcess(0x1F0FFF, False, pid)  # PROCESS_ALL_ACCESS
    bytes_escritos = ctypes.c_size_t()
    tamanho = len(DADOS_RESET_GLOBAL)

    # Injeta os 32MB na posição correta da RAM do emulador
    sucesso = kernel32.WriteProcessMemory(
        processo,
        ctypes.c_void_p(endereco_alvo),
        DADOS_RESET_GLOBAL,
        tamanho,
        ctypes.byref(bytes_escritos)
    )

    kernel32.CloseHandle(processo)
    return sucesso
