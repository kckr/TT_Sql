from datetime import datetime

import pyodbc


class DbUtil:

    def __init__(self, dbname, tablename):  # class constructor
        self.dbname = dbname  #
        self.tablename = tablename

        self.conn = None

    def connect(self):  # initiates the connection
        # connection string
        # server = open("server", "+r")
        # server_name = server.readline()
        # server.close()
        conn_str = """Driver={ODBC Driver 13 for SQL Server}; \
                                             Server=FIESPSPSQL01,51566;\
                                             Database=""" + self.dbname + """; \
                                             UID=Production; \
                                             PWD=Production123; \
                                            ;"""
        self.conn = pyodbc.connect(conn_str, autocommit=True)  # pyodbc connection
        cursor = self.conn.cursor()  # cursor object

        return cursor

    def torque_data(self):
        cursor = self.connect()

        record = cursor.execute("""SELECT *
                                          FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]""").fetchall()
        # for row in cursor.tables():
        #     print(row.table_name)
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        table_n = []

        # print(table_n)

        return record

    def screw_data(self, screw):
        cursor = self.connect()
        global screw_qty
        # sql = """SELECT [screw_qty]
        #
        #                          FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
        #                       WHERE screw_id = '""" + str(screw) + """'"""
        # cursor = self.connect()
        results = cursor.execute("""SELECT [screw_qty]

                                 FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                              WHERE screw_id = '""" + str(screw) + """'""").fetchall()
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        for x in results:
            screw_qty = x[0]

        return screw_qty

    def screw_data_table(self, screw, sn):
        cursor = self.connect()
        # sql = """SELECT [BARCODE],
        # convert(varchar(25), getdate(), 120) [ADDTIME],
        # [TORQUE],
        # [ANGLE],
        # [SCREW],
        # [Screw_Number]
        #
        #                             FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
        #                          WHERE BARCODE = '""" + str(sn) + """' AND SCREW = '""" + str(
        #     screw) + """'AND  Screw_Number is not Null"""

        results = cursor.execute("""SELECT [BARCODE],
         [ADDTIME],
        [TORQUE],
        [ANGLE],
        [SCREW],
        [Screw_Number]

                                    FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                 WHERE BARCODE = '""" + str(sn) + """' AND SCREW = '""" + str(
            screw) + """'AND  Screw_Number is not Null""").fetchall()
        cursor.close()
        self.conn.close()  # closing the connection

        return [tuple(row) for row in results]

    def screw_count(self, sn, screw):
        global screw_count
        cursor = self.connect()
        # sql = """SELECT COUNT(*)
        #                             FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
        #                          WHERE BARCODE = '""" + str(sn) + """' AND SCREW = '""" + str(
        #     screw) + """'AND  Screw_Number is not Null"""

        results = cursor.execute( """SELECT COUNT(*)       
                                    FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                 WHERE BARCODE = '""" + str(sn) + """' AND SCREW = '""" + str(
            screw) + """'AND  Screw_Number is not Null""").fetchall()
        cursor.close()
        self.conn.close()
        for x in results:
            screw_count = x[0]
        return screw_count

    def screw_rework_count_history(self, sn, screw):
        cursor = self.connect()
        sql = """SELECT COUNT(Screw_Num_History) as Screw_Num_History       
                                      FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                   WHERE [BARCODE] = '""" + str(sn) + """' AND [SCREW] = '""" + str(screw) + """'"""

        results = cursor.execute(sql).fetchall()
        cursor.close()
        self.conn.close()
        for x in results:
            return x[0]

    def check_screw_num_history(self, sn, screw):
        cursor = self.connect()
        sql = """SELECT [Screw_Num_History]       
                                       FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                    WHERE [BARCODE] = '""" + str(sn) + """' AND [SCREW] = '""" + str(
            screw) + """' AND Screw_Num_History is NOT NULL ORDER BY Rework_Date DESC;"""

        results = cursor.execute(sql).fetchall()
        cursor.close()
        self.conn.close()
        return results

    def check_screw_num(self, sn, screw):
        cursor = self.connect()
        # sql = """SELECT [Screw_Number]
        #                            FROM [""" + self.dbname + """].[dbo].[""" + self.torquetablename + """]
        #                          WHERE [BARCODE] = '""" + str(sn) + """' AND [SCREW] = '""" + str(
        #     screw) + """' AND  Screw_Number is not Null ORDER BY Screw_Number;"""

        results = cursor.execute("""SELECT [Screw_Number]       
                                   FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                 WHERE [BARCODE] = '""" + str(sn) + """' AND [SCREW] = '""" + str(
            screw) + """' AND  Screw_Number is not Null ORDER BY Screw_Number""").fetchall()
        # screw_num_list = [x for x in results]
        cursor.close()
        self.conn.close()
        return results

    def check_screw_num_history_all(self, sn, screw):
        cursor = self.connect()
        sql = """SELECT [Screw_Num_History]       
                                    FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                 WHERE [BARCODE] = '""" + str(sn) + """' AND [SCREW] = '""" + str(
            screw) + """' AND  [Screw_Num_History] is NOT NULL"""

        results = cursor.execute(sql).fetchall()
        screw_num_history_list = [x[0] for x in results]
        cursor.close()
        self.conn.close()
        return screw_num_history_list

    def addBarcode(self, barcode, date, time, torque, angle, enumber, sop, screw, prim_key,
                   count):  # insert data to the table
        cursor = self.connect()
        update = """INSERT INTO  [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                                       ([BARCODE]
                                                         ,[ADDTIME]
      ,[TOTALTIME]
      ,[TORQUE]
      ,[ANGLE]
      ,[E_Number]
      ,[SOP]
      ,[SCREW]
      ,[MAIN_ID],
      [Screw_Number])VALUES('""" + str(
            barcode) + """', '""" + date + """', '""" + str(time) + """','""" + str(torque) + """','""" + str(
            angle) + """','""" + str(enumber) + """', '""" + str(sop) + """', '""" + str(screw) + """', '""" + str(
            prim_key) + """', '""" + str(count + 1) + """');"""

        print(update)
        insert = cursor.execute(update)
        cursor.commit()
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        # print(update)
        return insert

    def addBarcode_repolling(self, barcode, date, time, torque, angle, enumber, sop, screw, prim_key,
                             count):  # insert data to the table
        cursor = self.connect()
        update = """INSERT INTO [""" + self.dbname + """].[dbo].[""" + self.tablename + """]([BARCODE]
                                                         ,[ADDTIME]
      ,[TOTALTIME]
      ,[TORQUE]
      ,[ANGLE]
      ,[E_Number]
      ,[SOP]
      ,[SCREW]
      ,[MAIN_ID],
      [Screw_Number])VALUES('""" + str(
            barcode) + """', '""" + date + """', '""" + str(time) + """','""" + str(torque) + """','""" + str(
            angle) + """','""" + str(enumber) + """', '""" + str(sop) + """', '""" + str(screw) + """', '""" + str(
            prim_key) + """', '""" + str(count) + """');"""

        insert = cursor.execute(update)
        cursor.commit()
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        # print(update)
        return insert

    def check_barcode(self, barcode):
        cursor = self.connect()

        record = cursor.execute("""SELECT distinct [BARCODE],
        [HOST_SN]

                                                          FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                                                          WHERE [BARCODE] = '""" + str(barcode) + """'""").fetchall()

        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        return record

    def check_screw_number(self, barcode):
        cursor = self.connect()
        sql = """SELECT COALESCE(Screw_Num_History, Null) ScrewNum

                                FROM [""" + self.dbname + """].[dbo].[""" + self.tablename + """]
                              WHERE BARCODE = '""" + str(barcode) + """'"""

        results = cursor.execute(sql).fetchall()
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        for x in results:
            if x[0] is not None:
                print(x)
                return x[0]

    def add_rework_info(self, barcode, date, screw_num, rework_text):
        cursor = self.connect()
        rework_time = datetime.now()
        sql = """UPDATE [Torque_Tool].dbo.[Torque_Data]
           SET 
           [Screw_Number] = NULL,
           [Screw_Num_History] = '""" + str(screw_num) + """',        
           [REWORK] = '""" + str(rework_text) + """',
           [Rework_Date] = '""" + str(rework_time) + """'
                                 WHERE MAIN_ID = '""" + str(barcode + date) + """'"""

        print(sql)

        cursor.execute(sql)

        update = cursor.rowcount
        cursor.commit()
        print('row_count')
        print(update)
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        return update

    def nullify_rework_history(self, barcode):
        cursor = self.connect()
        sql = """UPDATE [Torque_Tool].dbo.[Torque_Data]
           SET 
           [Screw_Num_History] = NULL

           WHERE [BARCODE] = '""" + str(barcode) + """'"""

        # print(sql)

        cursor.execute(sql)

        update = cursor.rowcount
        cursor.commit()
        cursor.close()  # closing the cursor
        self.conn.close()  # closing the connection
        return update
