# Para instalar dependencias
# pip install fastapi uvicorn

# Para iniciar el servicio
# uvicorn main:app --reload

from fastapi import FastAPI
from pydantic import BaseModel
import boto3
import os
import io
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

s3_client = boto3.client('s3')
bucket_name = os.getenv('BUCKET_NAME')

#Punto 2
#a) Implemente un endpoint POST que reciba nombre, edad y altura
class Item(BaseModel): # BaseModel es una clase que nos va permitir validar el envío de datos por POST
    nombre: str
    edad: int
    altura: float 

#b) Método POST que guarda los datos en un CSV
@app.post("/items/")
def create_item(item: Item):
    key = f"items/{"ame"}.csv"
    
    # Create CSV content
    csv_content = f"nombre,edad,altura\n{item.nombre},{item.edad},{item.altura}"
    
    s3_client.put_object(
        Bucket=bucket_name,
        Key=key,
        Body=csv_content,
        ContentType='text/csv'
    )
    
    response = s3_client.list_objects_v2(Bucket=bucket_name)
    #Verifico cuantos archivos hay en el S3
    file_count = response.get('KeyCount', 0)
    
    return {
        "message": "The person: " + item.nombre + " was created successfully",
        "total_files_in_bucket": file_count
    }
#c) Implemente un método GET que retorne el número de filas
@app.get("/csv-count/")
def count_csv_rows():
    response = s3_client.list_objects_v2(Bucket=bucket_name, Prefix="items/")
    
    total_rows = 0
    if 'Contents' in response:
        for obj in response['Contents']:
            if obj['Key'].endswith('.csv'):
                csv_obj = s3_client.get_object(Bucket=bucket_name, Key=obj['Key'])
                csv_content = csv_obj['Body'].read().decode('utf-8')
                #Contar número de filas
                lines = csv_content.strip().split('\n')
                if len(lines) > 1:  
                    total_rows += len(lines) - 1 #Contar número de filas - menos el header
    
    return {"total_csv_rows": total_rows}


