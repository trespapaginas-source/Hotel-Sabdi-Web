"""Lugares cercanos a la cabaña: aquí se editan; la página se arma sola con `python3 build.py`.

Cada foto va en public/assets/images/cabana/ con el nombre indicado en "foto"; "foco" es el punto que
no se debe recortar. Mientras el archivo no exista, la tarjeta muestra el espacio pendiente. "credito"
no se muestra en la web (pedido del cliente): queda como registro de las fotos Creative Commons.

Distancias y tiempos: entregados con el encargo (22 de diciembre de 2026), medidos desde la cabaña.
"""

DESTINOS = [
    {
        "nombre": "Playa de Santa Verónica",
        "direccion": "Santa Verónica, Juan de Acosta, Atlántico",
        "distancia": "500 m",
        "tiempo": "6 a 8 min",
        "transporte": "caminando",
        "foto": "destino-playa-santa-veronica.webp",
        "foco": "30% 60%",
        "mapa": "Playa de Santa Verónica, Juan de Acosta, Atlántico",
        "credito": None,
    },
    {
        "nombre": "Parador Sombrero Vueltiao",
        "direccion": "Vía al Mar, km 37, anillo vial de Santa Verónica, Juan de Acosta",
        "distancia": "2,5 km",
        "tiempo": "3 a 4 min",
        "transporte": "carro",
        "foto": "destino-sombrero-vueltiao.webp",
        "foco": "20% 50%",
        "mapa": "Parador Turístico Sombrero Vueltiao, Juan de Acosta, Atlántico",
        "credito": {
            "autor": "Tecsie (Augusto Sisa)",
            "pagina": "https://commons.wikimedia.org/wiki/File:Sombrero_Vueltiao_Parador_Turistico_2.JPG",
            "licencia": "CC BY-SA 3.0",
            "licencia_url": "https://creativecommons.org/licenses/by-sa/3.0/",
        },
    },
    {
        "nombre": "La Casa Voltiá",
        "direccion": "Vía al Mar, km 65, Juan de Acosta, Atlántico",
        "distancia": "8,1 km",
        "tiempo": "12 a 14 min",
        "transporte": "carro",
        "foto": "destino-casa-voltia.webp",
        "foco": "50% 55%",
        "mapa": "La Casa Voltiá, Juan de Acosta, Atlántico",
        "credito": None,
    },
    {
        "nombre": "Volcán del Totumo",
        "direccion": "Junto a la Ciénaga del Totumo, Santa Catalina, Bolívar",
        "distancia": "25,4 km",
        "tiempo": "28 a 30 min",
        "transporte": "carro",
        "foto": "destino-volcan-totumo.webp",
        "foco": "68% 50%",
        "mapa": "Volcán de Lodo El Totumo, Santa Catalina, Bolívar",
        "credito": {
            "autor": "Lolito24",
            "pagina": "https://commons.wikimedia.org/wiki/File:Volc%C3%A1n_del_totumo,_Santa_Catalina,_Bolivar.jpg",
            "licencia": "CC BY-SA 4.0",
            "licencia_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        },
    },
    {
        "nombre": "Salinas de Galerazamba",
        "direccion": "Corregimiento de Galerazamba, Santa Catalina, Bolívar",
        "distancia": "23 km",
        "tiempo": "30 a 40 min",
        "transporte": "carro",
        "foto": "destino-salinas-galerazamba.webp",
        "foco": "50% 60%",
        "mapa": "Salinas de Galerazamba, Santa Catalina, Bolívar",
        "credito": None,
    },
]
