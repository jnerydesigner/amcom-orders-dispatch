import csv
import json
import random
import time
from pathlib import Path

def generate_csv(csv_filename, num_orders=200_000):
    """
    Gera um arquivo CSV com 'num_orders' linhas.
    Cada linha representa um pedido, contendo:
    orderId, marketId,
    product1_id, product1_name, product1_unit, product1_price, product1_qtd,
    product2_id, product2_name, product2_unit, product2_price, product2_qtd
    """
    fieldnames = [
        "orderId", "marketId",
        "product1_id", "product1_name", "product1_unit", "product1_price", "product1_qtd",
        "product2_id", "product2_name", "product2_unit", "product2_price", "product2_qtd"
    ]
    
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        
        for order_id in range(1, num_orders + 1):
            # Gera dados (pode customizar ou deixar fixo)
            market_id = random.randint(1, 50)  # Exemplo: marketId varia de 1 a 50
            product1_id = random.randint(1, 100)
            product2_id = random.randint(1, 100)
            
            row = {
                "orderId": order_id,
                "marketId": market_id,
                
                "product1_id": product1_id,
                "product1_name": f"Cerveja_{product1_id}",
                "product1_unit": "cx",
                "product1_price": f"{random.uniform(10, 25):.2f}",
                "product1_qtd": random.randint(1, 10),
                
                "product2_id": product2_id,
                "product2_name": f"Cerveja_{product2_id}",
                "product2_unit": "cx",
                "product2_price": f"{random.uniform(10, 25):.2f}",
                "product2_qtd": random.randint(1, 10),
            }
            
            writer.writerow(row)


def csv_to_json(csv_filename, json_filename):
    """
    Lê o CSV gerado e converte cada linha em um objeto JSON no formato:
    {
        "marketId": <marketId>,
        "products": [
            {"id": ..., "name": ..., "unit": ..., "price": ..., "qtd": ...},
            {"id": ..., "name": ..., "unit": ..., "price": ..., "qtd": ...}
        ]
    }
    Salva todos os objetos em um array dentro de 'json_filename'.
    """
    orders_json = []
    
    with open(csv_filename, mode="r", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            # Constrói o objeto JSON de cada pedido
            order_obj = {
                "marketId": int(row["marketId"]),
                "products": [
                    {
                        "id": int(row["product1_id"]),
                        "name": row["product1_name"],
                        "unit": row["product1_unit"],
                        "price": row["product1_price"],
                        "qtd": int(row["product1_qtd"])
                    },
                    {
                        "id": int(row["product2_id"]),
                        "name": row["product2_name"],
                        "unit": row["product2_unit"],
                        "price": row["product2_price"],
                        "qtd": int(row["product2_qtd"])
                    }
                ]
            }
            orders_json.append(order_obj)
    
    # Salva em formato JSON (array)
    with open(json_filename, mode="w", encoding="utf-8") as jf:
        json.dump(orders_json, jf, ensure_ascii=False)


def send_to_queue(order):
    """
    Função de exemplo para 'enviar' o pedido a uma fila.
    Aqui, apenas imprimimos o pedido.
    Substitua pela lógica real de integração com RabbitMQ, Kafka etc.
    """
    # Exemplo: printar ou fazer qualquer tratamento
    print(f"Enviando pedido para a fila: {order}")


def dispatch_orders(json_filename, rate=10, max_orders=None):
    """
    Lê o arquivo JSON e 'dispara' os pedidos em um intervalo controlado.
    
    :param json_filename: caminho do arquivo JSON gerado.
    :param rate: quantos pedidos por segundo serão enviados.
    :param max_orders: quantos pedidos no total queremos disparar (None = todos).
    """
    with open(json_filename, mode="r", encoding="utf-8") as jf:
        orders = json.load(jf)
    
    if max_orders is not None:
        orders = orders[:max_orders]
    
    # Dispara no ritmo 'rate' pedidos por segundo
    interval = 1.0  # 1 segundo
    count = 0
    batch = []
    
    for order in orders:
        batch.append(order)
        count += 1
        
        # Quando atinge a 'rate', envia e aguarda 1 segundo
        if count == rate:
            # Envia pedidos acumulados
            for o in batch:
                send_to_queue(o)
            
            # Limpa batch e zera contador
            batch.clear()
            count = 0
            
            # Espera 1 segundo antes de continuar
            time.sleep(interval)
    
    # Se sobrou algo no batch, envia
    if batch:
        for o in batch:
            send_to_queue(o)


def main():
    csv_file = "orders.csv"
    json_file = "orders.json"
    
    # 1. Gera CSV com 200.000 registros
    print("Gerando CSV com 200.000 registros...")
    generate_csv(csv_file, num_orders=200)
    print(f"Arquivo CSV gerado: {csv_file}")
    
    # 2. Converte CSV para JSON
    print("Convertendo CSV para JSON...")
    csv_to_json(csv_file, json_file)
    print(f"Arquivo JSON gerado: {json_file}")
    
    # 3. Dispara pedidos (exemplo: 10 pedidos/segundo)
    print("Disparando pedidos para a fila (10 por segundo, apenas 100 pedidos para teste)...")
    dispatch_orders(json_file, rate=10, max_orders=100)
    
    print("Finalizado!")


if __name__ == "__main__":
    # Verifica se os arquivos já existem para não sobrescrever (opcional)
    if Path("orders.csv").exists() or Path("orders.json").exists():
        print("ATENÇÃO: 'orders.csv' ou 'orders.json' já existem. Se quiser recriar, apague ou renomeie.")
    
    main()
