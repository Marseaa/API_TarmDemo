from core import aguardar, gerar_orientacoes

def main():
    if not aguardar(timeout_total=600):
        print("❌ Servidor não respondeu a tempo.")
        return

    print("\n=== SISTEMA DE ORIENTAÇÕES MÉDICAS (Modo CLI) ===")
    print("Digite a queixa ou 'sair' para encerrar.\n")

    while True:
        queixa = input("Queixa: ").strip()
        if not queixa:
            continue
        if queixa.lower() == "sair":
            print("👋 Encerrado.")
            break

        resultado = gerar_orientacoes(queixa)
        if resultado:
            print("\n" + "="*60)
            print(resultado)
            print("="*60 + "\n")
        else:
            print("⚠️ Não foi possível obter orientações.\n")


if __name__ == "__main__":
    main()
