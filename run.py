import csv
import random
import time
import requests
from pathlib import Path

def generate_csv(csv_filename, num_orders=10):
    """
    Gera um arquivo CSV com 'num_orders' linhas.
    Cada linha representa um pedido com 1 a 5 produtos, contendo:
    marketId, product_id_1, product_qtd_1, ..., product_id_5, product_qtd_5
    """
    if Path(csv_filename).exists():
        print(f"ATENÇÃO: '{csv_filename}' já existe. Se quiser recriar, apague ou renomeie.")
    
    # Definindo os nomes dos campos para até 5 produtos
    fieldnames = ["marketId"]
    for i in range(1, 6):  # De 1 a 5 produtos
        fieldnames.extend([f"product_id_{i}", f"product_qtd_{i}"])
    
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        
        for _ in range(num_orders):
            market_id = random.randint(1, 50)
            num_products = random.randint(1, 5)  # Número aleatório de produtos (1 a 5)
            
            # Gera produtos com IDs únicos
            product_ids = random.sample(range(1, 11), num_products)  # IDs de 1 a 10, sem repetição
            row = {"marketId": market_id}
            
            # Preenche os campos dos produtos gerados
            for i in range(5):  # Sempre 5 pares de colunas, preenchendo apenas os necessários
                if i < num_products:
                    row[f"product_id_{i+1}"] = product_ids[i]
                    row[f"product_qtd_{i+1}"] = random.randint(1, 10)
                else:
                    row[f"product_id_{i+1}"] = ""  # Campos vazios para produtos não utilizados
                    row[f"product_qtd_{i+1}"] = ""
            
            writer.writerow(row)
    
    print(f"Arquivo CSV '{csv_filename}' gerado com {num_orders} pedidos.")


def send_orders_one_by_one(csv_filename, url="http://localhost:8888/orders", interval=1, max_orders=100):
    """
    Lê o CSV e envia cada pedido (1 por requisição) para 'url' via POST,
    aguardando 'interval' segundos entre cada envio.
    """
    count_sent = 0
    
    with open(csv_filename, mode="r", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        
        for row in reader:
            # Constrói a lista de produtos dinamicamente
            products = []
            for i in range(1, 6):  # Verifica os 5 possíveis produtos
                product_id = row[f"product_id_{i}"]
                product_qtd = row[f"product_qtd_{i}"]
                if product_id and product_qtd:  # Só adiciona se ambos estiverem preenchidos
                    products.append({
                        "id": int(product_id),
                        "qtd": int(product_qtd)
                    })
            
            order_obj = {
                "marketId": int(row["marketId"]),
                "products": products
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
    order_request_time =20000
    
    generate_csv(csv_file, num_orders=order_request_time)
    
    send_orders_one_by_one(
        csv_filename=csv_file,
        url="http://localhost:8888/orders/cache",
        interval=0.1,
        max_orders=order_request_time
    )


if __name__ == "__main__":
    main()