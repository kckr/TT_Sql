
function alertValue() {
    let username = 'admin';
    let password = '0000';
    let response =  fetch('http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject', {method:'GET',
headers: {'Authorization': 'Basic ' + btoa(username + ":" + password)}});
let data =  response;
console.log(data);
};

 function alertValue(){
    let URL = 'http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject';
     let username = 'admin';
    let password = '0000';
    fetch(URL,
        {
            method: "GET",
           // body: JSON.stringify(),
            mode: 'cors',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Basic ' + btoa(username + ":" + password)
            }
        }
    ).then(response => response.json())
    .then(data => {
        console.log(data)
    })
    .catch((err) => {
        console.log(err)
        })
    };

 function alertValue() {
       let username = 'admin';
       let password = '0000';
       fetch('http://10.10.25.100:8081/api/v1.0/processdata/latestfinalvalueobject', {
           mode: 'cors',
           method: 'GET',
           headers: {
               'Content-Type': 'application/json',
               'Authorization': 'Basic ' + btoa(username + ":" + password)
           },
       })
           .then(response => response.json())
           .then(data => console.log(data))
           .catch(error => console.error(error));
   }