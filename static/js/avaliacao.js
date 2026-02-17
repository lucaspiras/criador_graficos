document.addEventListener("DOMContentLoaded", function () {

    const btn = document.getElementById("likeButton");
    const input = document.getElementById("curtidaInput");

    if (btn) {
        btn.addEventListener("click", function () {
            btn.classList.toggle("btn-success");
            btn.classList.toggle("btn-outline-success");

            if (input.value === "true") {
                input.value = "";
            } else {
                input.value = "true";
            }
        });
    }

});
