function passwordexpose_2() {
    var expose = document.getElementById("password");
    if (expose.type === "password") {
        expose.type = "text";
    } else {
        expose.type = "password";
    }
    }
