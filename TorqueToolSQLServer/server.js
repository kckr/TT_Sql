/* const express = require('express');
const app = express();
const port = 3000;
const path = require('path');

// ... Existing code ...

const openProtocol = require('node-open-protocol');

let op = openProtocol.createClient(4545, "169.254.1.1", () => {
    console.log("Connected!");

    op.subscribe("lastTightening", (err, data) => {
        if (err) {
            return console.log("Error on Subscribe", err);
        }

        startTightening(1, "ASDEDCUHBG34563EDFRCVGFR6");
    });
});

op.on("error", (error) => {
    console.log("Error on OpenProtocol", error);
});

op.on("lastTightening", (midData) => {
    console.log("Tightening received!", JSON.stringify(midData));
});

app.use(express.static(path.join(__dirname, '../dist/atlas-copco-software')));

app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, '../dist/atlas-copco-software/browser/home.html'));
});



app.get('/lastTightening', (req, res) => {
 
    console.log("Tightening received!", JSON.stringify(midData));
    startTightening(1, "ASDEDCUHBG34563EDFRCVGFR6");
  res.send("Tightening received!", JSON.stringify(midData));

});

app.listen(port, () => {
  console.log(`Server listening at http://localhost:${port}`);
});

function startTightening(parameterSetID, numberVIN) {
    // --> Abort Job --> Select Pset --> Set VehicleId --> Disable Tool --> Enable Tool

    op.command("abortJob", (err) => {
        if (err) {
            return console.log("Fail on abortJob", err);
        }

        op.command("selectPset", { payload: { parameterSetID } }, (err) => {

            if (err) {
                return console.log("Fail on selectPset", err);
            }

            op.command("vinDownload", { payload: { numberVIN } }, (err) => {

                if (err) {
                    return console.log("Fail on vinDownload", err);
                }

                op.command("disableTool", (err, data) => {

                    if (err) {
                        return console.log("Fail on disableTool", err);
                    }

                    op.command("enableTool", (err, data) => {

                        if (err) {
                            return console.log("Fail on enableTool", err);
                        }

                        console.log("waiting for the operator to tighten");
                    });
                });
            });
        });
    });
}

 */
//import express from 'express'

const express = require('express');
const openProtocol = require('node-open-protocol');
const { Server } = require('socket.io');
const path = require('path');
const http = require('http');
const app = express();
const httpServer = http.createServer(app);
const io = new Server(httpServer); // Pass httpServer to Server constructor
const fs = require('fs'); // Import the fs module
const port = 3000;

const db = await JSONFilePreset('mainDb.json', { torqueData: [] })
//const sopDb = await JSONFilePreset('sopDb.json', { sopData: [] })

app.use(express.json());
app.use(express.static('public')); // Serve static files from the 'public' directory

app.use(express.static(path.join(__dirname, '../dist/atlas-copco-software')));

app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, '../dist/atlas-copco-software/browser/main.html'));
});

let op;

io.on('connection', (socket) => {
    console.log('a user connected');
    socket.on('disconnect', () => {
      console.log('user disconnected');
    });
  });
app.post('/start-tightening', (req, res) => {
    const { parameterSetID, numberVIN, ip, port } = req.body;

    // Initialize Open Protocol client with provided IP and port
    op = openProtocol.createClient(port, ip, () => {
        console.log("Connected!");
            console.log(ip)
            op.subscribe("lastTightening", (err, data) => {
                if (err) {
                    return console.log("Error on Subscribe", err);
                }
        
                startTightening(parameterSetID, numberVIN);
            });
        
        //console.log(numberVIN)
         res.send({ message: 'Tightening process started' });
    });

    op.on("error", (error) => {
        console.log("Error on OpenProtocol", error);
         res.status(500).send({ error: 'Connection error' });
    });
    op.on("lastTightening", (midData) => {
        let mid_json = JSON.stringify(midData)
      console.log("Tightening received!", JSON.stringify(midData));
      io.emit('lastTightening', JSON.stringify(midData));
      // Check torqueStatus and push to db if OK
    if (mid_json.payload.torqueStatus === "OK") {
        const dataToPush = {
          tighteningStatus: mid_json.payload.tighteningStatus,
          torqueControllerName: mid_json.payload.torqueControllerName,
          numberVIN: mid_json.payload.numberVIN,
          torque: mid_json.payload.torque,
          angle: mid_json.payload.angle,
          timeStamp: mid_json.payload.timeStamp
        };
        db.torqueData.push(dataToPush);
        console.log("Data pushed to db:", dataToPush);
        // Write data to JSON file
      fs.writeFile('output.json', JSON.stringify(dataToPush, null, 2), (err) => {
        if (err) {
          console.error('Error writing to file', err);
        } else {
          console.log('Data written to file');
        }
      });
      }

    });
});



// Your existing Open Protocol commands...

function startTightening(parameterSetID, numberVIN) {
  // --> Abort Job --> Select Pset --> Set VehicleId --> Disable Tool --> Enable Tool
console.log('tightening started')
  op.command("abortJob", (err) => {
      if (err) {
          return console.log("Fail on abortJob", err);
      }

      op.command("selectPset", { payload: { parameterSetID } }, (err) => {

          if (err) {
              return console.log("Fail on selectPset", err);
          }

          op.command("vinDownload", { payload: { numberVIN } }, (err) => {

              if (err) {
                  return console.log("Fail on vinDownload", err);
              }

              op.command("disableTool", (err, data) => {

                  if (err) {
                      return console.log("Fail on disableTool", err);
                  }

                  op.command("enableTool", (err, data) => {

                      if (err) {
                          return console.log("Fail on enableTool", err);
                      }

                      console.log("waiting for the operator to tighten");
                  });
              });
          });
      });
  });
}

httpServer.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});



