const status = document.getElementById("status");

const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");

startBtn.addEventListener("click", startJarvis);
stopBtn.addEventListener("click", stopJarvis);


async function updateStatus() {

    const response = await fetch("http://127.0.0.1:5000/status");

    const data = await response.json();

    console.log(data);

    if (data.status === "online") {
        status.textContent = "Status: Online";
    } else {
        status.textContent = "Status: Offline";
    }

}

async function startJarvis() {

    const response = await fetch("http://127.0.0.1:5000/start", {
        method: "POST"
    });

    const data = await response.json();

    console.log(data);

    await updateStatus();
}

async function stopJarvis() {

    const response = await fetch("http://127.0.0.1:5000/stop", {
        method: "POST"
    });

    const data = await response.json();

    console.log(data);

    await updateStatus();
}
