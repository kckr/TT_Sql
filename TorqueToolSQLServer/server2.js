import express from 'express';
import openProtocol from 'node-open-protocol';
import { Server } from 'socket.io';
import path from 'path';
import { fileURLToPath } from 'url';
import http from 'http';
import fs from 'fs/promises'; // Import the fs module

const app = express();
const httpServer = http.createServer(app);
const io = new Server(httpServer); // Pass httpServer to Server constructor

const port = 3000;

async function JSONFilePreset(filePath, defaultData) {
  try {
    // Check if the file exists
    await fs.access(filePath);
    // If the file exists, read and parse the data
    const data = await fs.readFile(filePath, 'utf8');
    return JSON.parse(data);
  } catch (error) {
    // If the file does not exist, create it with default data
    if (error.code === 'ENOENT') {
      await fs.writeFile(filePath, JSON.stringify(defaultData, null, 2));
      return defaultData;
    } else {
      throw error;
    }
  }
}

async function main() {
  const db = await JSONFilePreset('mainDb.json', { torqueData: [] });

  app.use(express.json());
  app.use(express.static('public')); // Serve static files from the 'public' directory

  const __filename = fileURLToPath(import.meta.url);
  const __dirname = path.dirname(__filename);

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
      console.log(ip);
      op.subscribe("lastTightening", (err, data) => {
        if (err) {
          return console.log("Error on Subscribe", err);
        }

        startTightening(parameterSetID, numberVIN);
      });

      res.send({ message: 'Tightening process started' });
    });

    op.on("error", (error) => {
      console.log("Error on OpenProtocol", error);
      res.status(500).send({ error: 'Connection error' });
    });

    op.on("lastTightening", async (midData) => {
      let mid_json = JSON.parse(JSON.stringify(midData));
      console.log("Tightening received!", mid_json);
      io.emit('lastTightening', mid_json);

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
        await fs.writeFile('output.json', JSON.stringify(dataToPush, null, 2));
        console.log('Data written to file');
      }
    });
  });

  // Your existing Open Protocol commands...

  function startTightening(parameterSetID, numberVIN) {
    // --> Abort Job --> Select Pset --> Set VehicleId --> Disable Tool --> Enable Tool
    console.log('tightening started');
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
}

main().catch(err => console.error(err));
