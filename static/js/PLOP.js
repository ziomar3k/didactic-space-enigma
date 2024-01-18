const toggleUsernameButton = document.getElementById("changeusernamebutton");
    const usernameField = document.getElementById("updatedusername");

    toggleUsernameButton.addEventListener("click", function() {
        if (usernameField.style.display === "none") {
            usernameField.style.display = "block";
        } else {
            usernameField.style.display = "none";
        }
    });

