import csv
import random
import time
import requests
from pathlib import Path

def generate_csv(csv_filename, num_orders=10):
    """
    Gera um arquivo CSV com 'num_orders' linhas.
    Cada linha representa um pedido, contendo:
    orderId, marketId,
    product1_id, product1_name, product1_unit, product1_price, product1_qtd,
    product2_id, product2_name, product2_unit, product2_price, product2_qtd
    """
    import os
    
    if Path(csv_filename).exists():
        print(f"ATENÇÃO: '{csv_filename}' já existe. Se quiser recriar, apague ou renomeie.")
    
    fieldnames = [
        "orderId", "marketId",
        "product1_id", "product1_name", "product1_unit", "product1_price", "product1_qtd",
        "product2_id", "product2_name", "product2_unit", "product2_price", "product2_qtd"
    ]
    
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        
        for order_id in range(1, num_orders + 1):
            market_id = random.randint(1, 50)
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
    
    print(f"Arquivo CSV '{csv_filename}' gerado com {num_orders} pedidos.")


def send_orders_one_by_one(csv_filename, url="http://localhost:8888/orders", interval=1, max_orders=100):
    """
    Lê o CSV e envia cada pedido (1 por requisição) para 'url' via POST,
    aguardando 'interval' segundos entre cada envio.

    :param csv_filename: Caminho do CSV com os pedidos.
    :param url: Endpoint para onde enviar os pedidos (padrão: http://localhost:8888/orders).
    :param interval: Quantos segundos esperar entre cada envio (padrão: 1s).
    :param max_orders: Quantidade máxima de pedidos a enviar (padrão: 100). Se None, envia todos.
    """
    count_sent = 0
    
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

            try:
                response = requests.post(url, json=order_obj)
                if 200 <= response.status_code < 300:
                    print(f"[{count_sent+1}] Pedido enviado com sucesso: {order_obj}")
                else:
                    print(f"[{count_sent+1}] Erro ao enviar (status={response.status_code}): {response.text}")
            except requests.exceptions.RequestException as e:
                print(f"[{count_sent+1}] Erro de conexão: {e}")
            
            count_sent += 1
            
            if max_orders is not None and count_sent >= max_orders:
                break
            
            time.sleep(interval)
    
    print(f"Total de pedidos enviados: {count_sent}")


def main():
    csv_file = "orders.csv"
    
    generate_csv(csv_file, num_orders=1000)
    
    send_orders_one_by_one(
        csv_filename=csv_file,
        url="http://localhost:8888/orders",
        interval=0.1,
        max_orders=100
    )


if __name__ == "__main__":
    main()
