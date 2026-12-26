"""API de préstamos. Código base entregado; infraestructura a cargo del alumno."""
import json
import os
import re

def response(code, value):
    return {"statusCode":code,"headers":{"Content-Type":"application/json"},
            "body":json.dumps(value,ensure_ascii=False)}

def table():
    import boto3
    return boto3.resource("dynamodb",region_name=os.getenv("AWS_REGION","us-east-1"),
        endpoint_url=os.environ.get("DDB_ENDPOINT")).Table(os.environ["TABLE_NAME"])

def handler(event, context):
    method=event.get("httpMethod","")
    path=event.get("path","").rstrip("/")
    if method=="GET" and path=="/health":
        return response(200,{"service":"sise-equipos","ok":True})
    if method=="POST" and path=="/prestamos":
        try:
            body=json.loads(event.get("body") or "{}")
            if not isinstance(body,dict): raise ValueError()
            item={k:body.get(k) for k in ("id","equipo","responsable","dias")}
            if not isinstance(item["id"],str) or not re.fullmatch(r"[A-Za-z0-9-]{1,40}",item["id"]): raise ValueError()
            if any(not isinstance(item[k],str) or not 1<=len(item[k].strip())<=80 for k in ("equipo","responsable")): raise ValueError()
            if type(item["dias"]) is not int or not 1<=item["dias"]<=7: raise ValueError()
        except (ValueError,TypeError):
            return response(400,{"error":"Datos inválidos: id, equipo, responsable y dias (1..7)"})
        try:
            table().put_item(Item=item,ConditionExpression="attribute_not_exists(id)")
        except Exception as exc:
            if getattr(exc,"response",{}).get("Error",{}).get("Code")=="ConditionalCheckFailedException":
                return response(409,{"error":"El id ya existe"})
            raise
        return response(201,item)
    match=re.fullmatch(r"/prestamos/([A-Za-z0-9-]{1,40})",path)
    if method=="GET" and match:
        item=table().get_item(Key={"id":match[1]},ConsistentRead=True).get("Item")
        if not item: return response(404,{"error":"Préstamo inexistente"})
        item["dias"]=int(item["dias"])
        return response(200,item)
    return response(404,{"error":"Ruta inexistente"})
