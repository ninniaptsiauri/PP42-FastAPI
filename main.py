from fastapi import FastAPI
from routers import user_routers, product_routers, auth_router


app = FastAPI()

app.include_router(user_routers)
app.include_router(product_routers)
app.include_router(auth_router)