import json
from datetime import datetime, timedelta
import requests
import constants

def get_api_flights(url):
    #Funcion que se encarga recuperar los vuelos desde una API
    try:
        headers = {'accept': 'application/json'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Lanza una excepción si hay un error HTTP
        flights_data = response.json()
        return flights_data
    except requests.exceptions.RequestException as e:
        # En caso de error, retornar una lista vacía o manejar el error según sea necesario
        return []

def get_flights(date_f, from_f, to_f):

    if constants.TYPE_ENV =='MOCK':
        data = [
            {
                "flight_number": "IB1",
                "departure_city": "MAD",
                "arrival_city": "BUE",
                "departure_datetime": "2025-01-01T01:00:00.000Z",
                "arrival_datetime": "2025-01-01T02:00:00.000Z"
            },{
                "flight_number": "IB2",
                "departure_city": "MAD",
                "arrival_city": "BUE",
                "departure_datetime": "2025-01-02T01:00:00.000Z",
                "arrival_datetime": "2025-01-02T02:00:00.000Z"
            }
            ,{
                "flight_number": "IB3",
                "departure_city": "MAD",
                "arrival_city": "BRA",
                "departure_datetime": "2025-01-02T21:00:00.000Z",
                "arrival_datetime": "2025-01-02T22:00:00.000Z"
            },
            {
                "flight_number": "IB4",
                "departure_city": "BRA",
                "arrival_city": "BUE",
                "departure_datetime": "2025-01-03T01:00:00.000Z",
                "arrival_datetime": "2025-01-03T04:00:00.000Z"
            }
        ]
    else:
        data = get_api_flights(constants.API_URL_FLIGHTS)

    return data

def get_events(flights_data, date_f, from_f, to_f):
    # Funcion para agrupar eventos  bajo ciertos criterios
    # Condiciones:
    # - Si el el vuelo concide la fecha con la fecha enviada, el origen del vuelo coincide con from  y el destino del vuelo coincide con el to - Ya es un caso VALIDO.
    # - Si la fecha provista coincide con el vuelo, la ciudad de origen provista coincide con el vuelo, pero no coincidel el destino , se busca que otro evento puede anexarse, donde
    #   . la ciudad de from del segundo vuelo 2, coincida con el to_f_ del vuelo 1;
    #   . la diferencia del inicio de vuelo 1 y la fecha de finalizacion del vuelo 2 , no debe ser mayor a 24HRs
    #   . La diferencia entre el la fecha finalizacion  del vuelo 1 y la fecha de inicio del vuelo 2 no debera ser mayor a 4 HS

    #Array para almacenar resultados 
    results = []
    
    # Convertir date_f a datetime para comparaciones
    try:
        target_date = datetime.strptime(date_f, "%Y-%m-%d").date()
    except ValueError:
        return json.dumps({"error": "Formato de fecha inválido. Use YYYY-MM-DD"})
    
    # Filtrar vuelos que parten en la fecha especificada
    # O que el destino sea igual a to_f, o que el origen sea igual a from_f
    valid_flights = []
    for flight in flights_data:
        try:
            dep_datetime = datetime.fromisoformat(flight["departure_datetime"].replace("Z", "+00:00"))
            if (dep_datetime.date() == target_date or 
                flight["arrival_city"] == to_f or 
                flight["departure_city"] == from_f):
                valid_flights.append(flight)
        except (KeyError, ValueError):
            continue
    
    # Buscar vuelos directos
    for flight in valid_flights[:]:  # Iterar sobre una copia para poder modificar la lista
        dep_datetime = datetime.fromisoformat(flight["departure_datetime"].replace("Z", "+00:00"))
        if flight["departure_city"] == from_f and flight["arrival_city"] == to_f and dep_datetime.date() == target_date:
            results.append({
                "connections": 1,
                "path": [{
                    "flight_number": flight["flight_number"],
                    "from": flight["departure_city"],
                    "to": flight["arrival_city"],
                    "departure_time": flight["departure_datetime"],
                    "arrival_time": flight["arrival_datetime"]
                }]
            })
            valid_flights.remove(flight)  # Eliminar el elemento encontrado de valid_flights para optimizar la busqueda del caso 2
    
    # Buscar vuelos con conexión (2 vuelos)
    for first_flight in valid_flights:
        f_dep_datetime = datetime.fromisoformat(first_flight["departure_datetime"].replace("Z", "+00:00"))
        if first_flight["departure_city"] == from_f and f_dep_datetime.date() == target_date:
            # Buscar segundo vuelo que conecte
            for second_flight in valid_flights:
                # Verificar condiciones de conexión
                if (first_flight["arrival_city"] == second_flight["departure_city"] and
                    second_flight["arrival_city"] == to_f):
                    #Posible candidato a segunda combinacion

                    # Parsear fechas para comparar
                    try:
                        #Fecha de inicio de primer vuelo
                        first_departure = datetime.fromisoformat(first_flight["departure_datetime"].replace("Z", "+00:00"))
                        #Fecha de aterrizaje primer vuelo
                        first_arrival = datetime.fromisoformat(first_flight["arrival_datetime"].replace("Z", "+00:00"))
                        #Fecha de despegue de segundo vuelo
                        second_departure = datetime.fromisoformat(second_flight["departure_datetime"].replace("Z", "+00:00"))
                        #Fecha de aterrizaje de segundo vuelo
                        second_arrival = datetime.fromisoformat(second_flight["arrival_datetime"].replace("Z", "+00:00"))
                        
                        # Calcular diferencia de tiempo de conexion entre vuelos
                        time_diff_nexo = second_departure - first_arrival
                        
                        time_diff_flight = second_arrival - first_departure

                        # Verificar condiciones:
                        # 1. arrival_datetime del primero < departure_datetime del segundo
                        # 2. La diferencia entre vuelo y vuelo no debe ser mayor a 4 horas
                        # 3. La diferencia entre inicio primer vuelo y llegada de segundo vuelo no debe ser mayor a 24 horas
                        if (first_arrival < second_departure and
                            time_diff_nexo <= timedelta(hours=constants.MAXIMO_HS_NEXO) and
                            time_diff_flight <= timedelta(hours=constants.MAXIMO_HS_VIAJE)):
                            
                            results.append({
                                "connections": 2,
                                "path": [
                                    {
                                        "flight_number": first_flight["flight_number"],
                                        "from": first_flight["departure_city"],
                                        "to": first_flight["arrival_city"],
                                        "departure_time": first_flight["departure_datetime"],
                                        "arrival_time": first_flight["arrival_datetime"]
                                    },
                                    {
                                        "flight_number": second_flight["flight_number"],
                                        "from": second_flight["departure_city"],
                                        "to": second_flight["arrival_city"],
                                        "departure_time": second_flight["departure_datetime"],
                                        "arrival_time": second_flight["arrival_datetime"]
                                    }
                                ]
                            })
                    except (KeyError, ValueError):
                        continue
    return results