const countElement = document.querySelector("#count");
const messageElement = document.querySelector("#message");
const increaseButton = document.querySelector("#increase");
const decreaseButton = document.querySelector("#decrease");
const resetButton = document.querySelector("#reset");

let count = 0;

function render() {
  countElement.textContent = count;
  countElement.classList.toggle("negative", count < 0);

  if (count === 10) {
    messageElement.textContent = "You reached 10!";
  } else {
    messageElement.textContent = "";
  }
}

function changeBy(amount) {
  count = count + amount;
  render();
}

increaseButton.addEventListener("click", function () {
  changeBy(1);
});

decreaseButton.addEventListener("click", function () {
  changeBy(-1);
});

resetButton.addEventListener("click", function () {
  count = 0;
  render();
});

render();