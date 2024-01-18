function passwordexpose() {
    var expose = document.getElementById("passwordinput-(showpassword)");
    if (expose.type === "password") {
        expose.type = "text";
    } else {
        expose.type = "password";
    }
    }