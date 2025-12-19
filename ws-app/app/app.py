from flask import Flask,jsonify, request
from flask_cors import CORS
from flask_httpauth import HTTPBasicAuth
import validations
import flights


app = Flask(__name__)
CORS(app)
auth = HTTPBasicAuth()

# AUTENTICATION METODO==================
# En este caso de TEST se usan hardcodeados
# En un futuro se puede enviar a una DB

users = {
    "app": "Energia2025",
    "admin": "Juncal291"
}

# METODO DE AUTENTICACION DE REST API
@auth.verify_password
def verify_password(username, password):
    # SE PUEDE ENVIAR LUEGO A UNA DB
    if username in users and users[username] == password:
        return username
    return None
#========================================


#ROUTE - SEARCH JOURNEYS
@app.route('/journeys/search', methods=['GET'])
@auth.login_required
def search_journeys():

    data = request.args

    # Inputs Validations
    key_values =['date','from','to']
    validations.validateKeyArgs(data, key_values)

    # Obtener parámetros de la query string
    date = request.args.get('date')
    from_location = request.args.get('from')
    to_location = request.args.get('to')

    flights_data = flights.get_flights(date, from_location, to_location)
    events = flights.get_events(flights_data, date, from_location, to_location)
    response_data = events

    return jsonify(response_data), 200
    

# = Init APP = 
if __name__ == '__main__':
    app.run(debug=True,port=5006)


