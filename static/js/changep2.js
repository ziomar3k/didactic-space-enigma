function passwordexpose() {
    var expose = document.getElementById("newpassword");
    if (expose.type === "password") {
        expose.type = "text";
    } else {
        expose.type = "password";
    }
    }

