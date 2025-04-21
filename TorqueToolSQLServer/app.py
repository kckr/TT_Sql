import json
import logging
import os
import signal
import socket
import sys
import time
import logging
from datetime import datetime
# from gevent.pywsgi import WSGIServer
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import requests
import polling
import json

from gevent.pywsgi import WSGIServer

from dbutil import DbUtil
from engineio.async_drivers import gevent

# from poll import logger, poll_api_endpoint


app = Flask(__name__)
# app.config["REDIS_URL"] = "redis://127.0.0.1"
# app.register_blueprint(sse, url_prefix='/stream')
socketio = SocketIO(app)

logger = logging.getLogger(__name__)


# api_url = "http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject"
def check_elements_exist(main_list, sub_list):
    return all(elem in main_list for elem in sub_list)


def poll_api_endpoint(api_url, headers, data, number_of_screws, frame, screw, timestamp, repolling):
    global torque, angle, date, screw_amount, next_screw_num
    sop_cnx = DbUtil('Torque_Tool', 'sop_data')
    data_cnx = DbUtil('Torque_Tool', 'Torque_Data')
    number_of_screws = sop_cnx.screw_data(screw)
    check_screw_count = data_cnx.screw_count(frame, screw)
    print(check_screw_count)
    count = 0
    time_stamp = timestamp

    print(repolling)
    WAIT_TIME = 3
    if check_screw_count:
        count = check_screw_count
    while count < number_of_screws:
        print(count)
        time.sleep(WAIT_TIME)
        try:

            # response = requests.get(api_url, headers=headers)
            # #
            # response_json = json.loads(response.text)
            # print(response_json)
            with open('succefulState.json') as f:
                d = json.load(f)
            # response = requests.get(api_url, headers=headers)
            # response_json = json.loads(response.text)
            response_json = d
            steps = response_json.get("Steps")
            state_final = response_json.get("General").get("State")

            date = response_json.get("General").get("Date")
            duration = response_json.get("General").get("Duration")

            step_5 = next((step for step in steps if step.get('StepNumber') == 5), None)

            # First date as Python datetime object , current timestamp
            date1 = datetime.strptime(time_stamp[:-1], '%Y-%m-%dT%H:%M:%S.%f')
            #
            # # Second date as JSON date string, date from the json
            date2 = datetime.strptime(date, '%Y-%m-%dT%H:%M:%S.%f')
            # print(date2)
            # print(date2 > date1)
            if repolling:  # if repolling is set to true
                print('this is repolling')
                if step_5 is not None and state_final == 'Ok':

                    torque = step_5.get('Torque').get("Value")

                    angle = step_5.get('Angle').get("Value")
                    prim_key = data[0] + date
                    print(prim_key)
                    check_screw_num = data_cnx.check_screw_num_history(frame, screw)
                    screw_list_from_db = data_cnx.check_screw_num(frame, screw)
                    screw_list = []
                    for x in screw_list_from_db:
                        screw_list.append(x[0])
                    # screw_list = [x for x in screw_list_from_db]
                    # hostname = socket.gethostname()
                    check_repolling = data_cnx.check_screw_num_history_all(frame, screw)

                    print('screw number history')
                    print(check_repolling)

                    print('added screws')
                    print(screw_list)

                    print(check_screw_count)
                    # next_screw_num = [x for x in check_screw_num[0]]

                    result = check_elements_exist(screw_list, check_repolling)
                    if result:
                        next_screw_num = [count + 1]


                    else:
                        # print(result)
                        next_screw_num = [x for x in check_screw_num[0] if check_screw_num]
                        # print(result)

                    print('next_screw_num')
                    print(next_screw_num)
                    try:
                        data_cnx.addBarcode_repolling(data[0], date, duration, torque, angle, data[1], data[2],
                                                      data[3],
                                                      prim_key, next_screw_num[0])

                        count += 1
                        # emit the count update

                        count = data_cnx.screw_count(frame, screw)
                        print('current count')
                        print(count)
                        socketio.emit('count update', {'count': count, 'number_of_screws': number_of_screws,
                                                       'screw_num': check_screw_num},
                                      namespace='/test')

                        # if
                        # event = wait_for_next_event()
                        # process_event(event)
                    except Exception as e:
                        count = data_cnx.screw_count(frame, screw)
                        socketio.emit('count update', {'count': count, 'number_of_screws': number_of_screws},
                                      namespace='/test')
                        logger.error(f"Error while inserting data: {e}")


                else:
                    print("StepNumber 5 not found, Last reading was not Ok")

                time.sleep(WAIT_TIME)

            else:
                if (date2 > date1) and step_5 is not None and state_final == 'Ok':

                    torque = step_5.get('Torque').get("Value")

                    angle = step_5.get('Angle').get("Value")
                    prim_key = data[0] + date

                    print(prim_key)
                    try:
                        data_cnx.addBarcode(data[0], date, duration, torque, angle, data[1], data[2],
                                            data[3],
                                            prim_key, count)

                        count += 1
                        # emit the count update

                        print(count)
                        count = data_cnx.screw_count(frame, screw)
                        socketio.emit('count update', {'count': count, 'number_of_screws': number_of_screws},
                                      namespace='/test')

                        # if
                        # event = wait_for_next_event()
                        # process_event(event)
                    except Exception as e:
                        count = data_cnx.screw_count(frame, screw)
                        socketio.emit('count update', {'count': count, 'number_of_screws': number_of_screws},
                                      namespace='/test')
                        logger.error(f"Error while inserting data: {e}")


                else:
                    print("StepNumber 5 not found, Last reading was not Ok")

                time.sleep(WAIT_TIME)

        except Exception as e:
            # Handle exceptions (e.g., connection errors, invalid JSON)
            logger.error(f"Error while polling API: {e}")
            time.sleep(WAIT_TIME)
        # return 'count'


# WAIT_TIME = 5
@socketio.on('connect', namespace='/test')
def test_connect():
    print('Client connected')


@socketio.on('disconnect', namespace='/test')
def test_disconnect():
    print('Client disconnected')


@app.route('/')
def hello_world():
    return render_template('main2.html')


@app.route('/latestvalue', methods=['GET', 'POST'])
def get_latest_value():
    sop_cnx = DbUtil('Torque_Tool', 'sop_data')
    data_cnx = DbUtil('Torque_Tool', 'Torque_Data')
    global num_of_screw
    # repolling = True
    ip = request.form['ip']
    headers = {
        'Authorization': 'Basic YWRtaW46MDAwMA=='
    }
    url = ip + "/api/v1.0/processdata/latestfinalvalueobject"
    payload = {}
    #
    # response = requests.request("GET", url, headers=headers, data=payload)
    # logging.basicConfig(level=logging.INFO)
    # print('running logs')
    # poll_api_endpoint(url, headers)

    # print(response.text)
    frame = request.form['frame']
    sop = request.form['sop']
    enumber = request.form['enumber']
    screw = request.form['screw']
    print(screw)
    time_stamp = request.form['timestamp']

    screw_qty = sop_cnx.screw_data(screw)  # total number of screws based on screw number from SOP data
    print('screw qty')
    print(screw_qty)

    print(enumber)
    data = [frame, sop, enumber, screw]
    # with open('succefulState.json') as f:
    #     d = json.load(f)
    #     response_json = d
    #     steps = response_json.get("Steps")
    #     state_final = response_json.get("General").get("State")
    #     date = response_json.get("General").get("Date")
    #     step_5 = next((step for step in steps if step.get('StepNumber') == 5), None)
    #     if step_5 is not None and state_final == 'Ok':
    #         print("StepNumber: ", step_5.get('StepNumber'))
    #         step_num = step_5.get('StepNumber')
    #
    #         print("Torque: ", step_5.get('Torque').get("Value"))
    #         torque = step_5.get('Torque').get("Value")
    #         # print(abs(15.00 - torque) <= 1)
    #         print("Angle: ", step_5.get('Angle').get("Value"))
    #         angle = step_5.get('Angle').get("Value")
    #         logger.info("This should be stored")
    #         logger.info(f" To be stored: Torque: {torque} Nm, Angle: {angle}°")
    #     else:
    #         print("StepNumber 5 not found, Last reading was not Ok")
    # local_connection.addBarcode('barcode', 'date', 'time', 'torque', 'angle', 'torque_nok', 'angle_nok')
    # sucess_screw = poll_api_endpoint(url, headers, data, num_of_screw)
    # for count in sucess_screw:
    #     print(f"Current count: {count}")
    #     sse.publish({"count": count}, type='countUpdate')
    #
    # return jsonify(success=True)
    check_screw_count = data_cnx.screw_count(frame,
                                             screw)  # total count that has been tightened excluding rework
    if check_screw_count == screw_qty:
        return jsonify({"success": True, "message": "All screws OK"})
    else:
        # repolling = False
        screw_list_from_db = data_cnx.check_screw_num(frame,
                                                      screw)  # screw list that has been tightened excluding rework
        screw_list = []
        for x in screw_list_from_db:
            screw_list.append(x[0])
        # hostname = socket.gethostname()
        check_repolling = data_cnx.check_screw_num_history_all(frame, screw)  # screw list in rework
        if check_repolling:
            result = check_elements_exist(screw_list, check_repolling)
            if result:
                print('everything good no need to repoll')
                # repolling = False  # choose if there's been reowrk
                poll_api_endpoint(url, headers, data, screw_qty, frame, screw, time_stamp, False)
            else:
                poll_api_endpoint(url, headers, data, screw_qty, frame, screw, time_stamp, True)
        else:
            poll_api_endpoint(url, headers, data, screw_qty, frame, screw, time_stamp, True)
        # return render_template('main2.html')
        return jsonify({"success": True, "message": "Polling"})


# @app.route('/screwdrivingsequences')
# def screwdrivingsequences():
#     url = "http://10.10.25.100:8081/api/v1.0/screwdrivingsequences"
#
#     response = requests.request("GET", url, headers=headers, data=payload)
#
#     print(response.text)
#     # with open('results.json') as f:
#     #     d = json.load(f)
#     #     return d
#     return response.text
#
#
# @app.route('/measurements')
# def measurements():
#     url = "http://10.10.25.100:8081/api/v1.0/processdata/measurements"
#
#     response = requests.request("GET", url, headers=headers, data=payload)
#
#     print(response.text)
#     # with open('results.json') as f:
#     #     d = json.load(f)
#     #     return d
#     return response.text

@app.route('/rework/<sn>/<screw>', methods=['GET'])
def rework(sn, screw):
    sn = sn
    screw = screw
    screw_table_data = DbUtil('Torque_Tool', 'Torque_Data').screw_data_table(screw, sn)
    print(json.dumps(screw_table_data))
    return json.dumps(screw_table_data)


@app.route('/getScrewNumbers/<sn>/<screw>', methods=['GET', 'POST'])
def get_screw_numbers(sn, screw):
    sn = sn
    screw = screw
    screw_list_from_db = DbUtil('Torque_Tool', 'Torque_Data').check_screw_num(sn, screw)
    screw_list = []
    for x in screw_list_from_db:
        screw_list.append(x[0])

    print('screw already added')
    print(screw_list)
    total_screw_qty = DbUtil('Torque_Tool', 'sop_data').screw_data(screw)
    screw_qty = range(1, total_screw_qty + 1)
    screw_qty_list = [x for x in screw_qty]
    print('screw that can be added')
    print(screw_qty_list)

    return jsonify({"success": True, "message": screw_list, "message2": screw_qty_list})


@app.route('/delrework', methods=['GET', 'POST'])
def rework_text():
    ip = request.form['ip']
    headers = {
        'Authorization': 'Basic YWRtaW46MDAwMA=='
    }
    url = ip + "/api/v1.0/processdata/latestfinalvalueobject"
    frame = request.form['frame']
    timestamp = request.form['timestamp']
    screw_num = request.form['screw_num']
    screw = request.form['screw']
    text = request.form['rework_text']
    print(text)
    check_screw_number_history = DbUtil('Torque_Tool', 'Torque_Data').check_screw_num_history(frame, screw)
    print('check_screw_number_history')
    # for x in check_screw_number_history:
    #     print(x)
    # print(x for x in check_screw_number_history)
    count_of_rework_screws = DbUtil('Torque_Tool', 'Torque_Data').screw_rework_count_history(
        frame, screw)  # check if history has value by counting the total values
    print('count_of_rework_screws')
    print(count_of_rework_screws)

    check_screw_number_count = DbUtil('Torque_Tool', 'Torque_Data').check_screw_num(frame,
                                                                                    screw)  # check the values of the screws that exist

    print('check_screw_number_count')
    print(check_screw_number_count)  # screws that are already tightened

    # check_screw_num = local_connection.check_screw_number(frame)
    # print('check_screw_num')
    # print(check_screw_num)
    # print('check_screw_number_count - check_screw_number_history_count')
    # print(check_screw_number_count - check_screw_number_history_count)
    # if check_rework_count < 1:
    #     local_connection.add_rework_info(frame, timestamp, screw_num, text)
    # else:
    #     return jsonify({"success": True, "message": 'Please screw the last rework first'})
    # screw_qty = local_connection.screw_data(screw)
    # a = CustomList([range(1, screw_qty)])
    # b = check_screw_number_history
    check_screw_count = DbUtil('Torque_Tool', 'Torque_Data').screw_count(frame,
                                                                         screw)  # value to limit while loop to the maximum number of screws allowed to tightened
    print('screw count')
    print(check_screw_count)
    # headers = {
    #     'Authorization': 'Basic YWRtaW46MDAwMA=='
    # }
    # url = "http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject"
    data = [frame, 'sop', 'enumber', screw]
    # if check_screw_count <= check_screw_count:  # value to limit while loop to the maximum number of screws allowed to tightened
    print('entering the polling')
    # poll_api_endpoint('url', 'headers', data, 3, frame, screw, timestamp, True)
    # return jsonify({"success": True, "message": timestamp})
    if count_of_rework_screws != 0:
        screw_list_from_db = DbUtil('Torque_Tool', 'Torque_Data').check_screw_num(frame, screw)
        screw_list = []
        for x in screw_list_from_db:
            screw_list.append(x[0])
        # screw_list = [x for x in screw_list_from_db if x[0] is not None]
        print('already added screws')
        print(screw_list)
        # hostname = socket.gethostname()
        check_repolling = DbUtil('Torque_Tool', 'Torque_Data').check_screw_num_history_all(frame, screw)
        print('screws with rework')
        print(check_repolling)

        print(all(item in check_repolling for item in screw_list))
        result = check_elements_exist(screw_list, check_repolling)

        if result:
            # repolling = False  # choose if there's been reowrk
            # for item in set(check_screw_number_history):
            # If the item is not already in list_b, append it
            # if item in check_screw_number_count:
            #     # if item in check_screw_number_count:
            #     #     if item is not None:
            #     #         self.list.append(self.deleted_item)
            #     #     self.list.remove(item)
            #     #     self.deleted_item = item
            #     # if x in check_screw_number_count:
            #     # if x == [i for i in check_screw_number_count if x not in check_screw_number_count]:
            #     print(item)
            #     local_connection.add_rework_info(frame, timestamp, screw_num,
            #                                      text)  # don't execute if there is already one to be filled
            #     poll_api_endpoint('url', 'headers', data, 3, frame, screw, timestamp, True)
            #     return jsonify({"success": True, "message": 'repolling'})
            # if item in check_screw_number_count:
            # return jsonify({"success": True, "message": 'Please screw the last rework first'})
            DbUtil('Torque_Tool', 'Torque_Data').add_rework_info(frame, timestamp, screw_num, text)
            # local_connection.nullify_rework_history(frame)
            poll_api_endpoint(url, 'headers', data, check_screw_count, frame, screw, timestamp, True)
            return jsonify({"success": True, "message": 'repolling'})
        else:
            return jsonify({"success": True, "message": 'Please screw the last rework first'})
    else:
        print('last rework none')
        DbUtil('Torque_Tool', 'Torque_Data').add_rework_info(frame, timestamp, screw_num, text)
        poll_api_endpoint(url, 'headers', data, check_screw_count, frame, screw, timestamp, True)
        return jsonify({"success": True, "message": 'repolling'})

    # check_screw_count = local_connection.screw_count(frame,
    #                                                  screw)  # value to limit while loop to the maximum number of screws allowed to tightened
    # print('screw count')
    # print(check_screw_count)
    # # headers = {
    # #     'Authorization': 'Basic YWRtaW46MDAwMA=='
    # # }
    # # url = "http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject"
    # data = [frame, 'sop', 'enumber', screw]
    # if check_screw_count < check_screw_count:  # value to limit while loop to the maximum number of screws allowed to tightened
    #     print('entering the polling')
    #     poll_api_endpoint('url', 'headers', data, 3, frame, screw, timestamp, True)
    #     return jsonify({"success": True, "message": timestamp})

    # else:
    #     return jsonify({"success": True, "message": timestamp})


@app.route('/stopServer', methods=['GET'])
def stopServer():
    # os.kill(os.getpid(), signal.SIGINT)
    # os.abort()

    return jsonify({"success": True, "message": "Server is shutting down..."})


# import eventlet
# from eventlet import wsgi
#
#
# def run_server():
#     server = eventlet.listen(('localhost', 5000))
#     wsgi.server(server, app)


if __name__ == '__main__':
    # run_server()
    http_server = WSGIServer(('127.0.0.1', 5000), app)
    http_server.serve_forever()
