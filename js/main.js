class GameObject {
    constructor(posX, posY, width, height) {
        // save the four values on this
        this.posX = posX
        this.posY = posY
        this.width = width
        this.height = height
        this.createDomElement();
    }

    createDomElement() {
        this.domElement = document.createElement("div");
        this.domElement.style.width = this.width + "px";
        this.domElement.style.height = this.height + "px";
        this.updatePosition();
        document.getElementById("board").appendChild(this.domElement);
    }

    updatePosition() {
        this.domElement.style.left = this.posX + "px";
        this.domElement.style.bottom = this.posY + "px";
    }
}

class Player extends GameObject {
    constructor() {
        super(50, 0, 120, 120) // posX, posY, width, height, in the parent's order
        //counter player image
        this.domElement.setAttribute("id", "player");
        this.imageCounter = 0;
        this.imageFilenames = ["newbod.png", "newbod1.png", "newbod2.png", "newbod3.png", "newbod4.png", "newbod5.png"];
        this.updatePlayerImage()
    }

    updatePlayerImage() {
        const imageName = this.imageFilenames[this.imageCounter];
        this.domElement.style.backgroundImage = `url('./css/${imageName}')`;
    }

    moveLeft() {
        if (this.posX > 0) {
            this.posX -= 10;
            this.updatePosition();
        }
    }

    moveRight() {
        if (this.posX + this.width < 800) {
            this.posX += 10;
            this.updatePosition();
        }
    }

    jump() {
        if (this.posY === 0) {
            this.posY += 100;
            this.updatePosition();
        }
    }

    fall() {
        if (this.posY !== 0) {
            this.posY -= 100;
            this.updatePosition();
        }
    }
}

class FallingBlock extends GameObject {
    constructor() {
        const width = 60;
        const posX = Math.floor(Math.random() * (800 - width + 1));
        super(posX, 900, width, 90)
        this.type = Math.floor(Math.random() * 6);
        this.blockImages = ["block1.png", "block2.png", "block3.png", "block4.png", "block5.png", "block6.png"];
        this.updateBlockImage();
        this.domElement.setAttribute("class", "block");
    }

    updateBlockImage() {
        const bodyName = this.blockImages[this.type];
        this.domElement.style.backgroundImage = `url('./css/${bodyName}')`;
        this.domElement.style.backgroundRepeat = 'no-repeat';
    }

    moveDown() {
        this.posY -= 3;
        this.updatePosition();
    }


}

class Game {
    constructor() {
        // the state: player, blocks array, timeLeft
        this.player = new Player()
        this.blocks = []
        this.timeLeft = 60
        // plus variables to hold the interval IDs (start them as null)
        this.loopId = null;
        this.spawnId = null;
        this.timerId = null;

    }

    start() {
        // start all three intervals (game loop, spawner, timer) and SAVE each ID
        this.loopId = setInterval(() => this.update(), 10);
        this.spawnId = setInterval(() => this.spawnBlock(), 1500);
        this.timerId = setInterval(() => this.tick(), 1000);
    }

    spawnBlock() {
        const newBlock = new FallingBlock();
        this.blocks.push(newBlock);
    }

    tick() {
        // once a second: count down, update the #timer display, end the game at 0
        this.timeLeft = this.timeLeft - 1;
        if (this.timeLeft >= 0) {
            document.getElementById("timer").innerHTML = this.timeLeft;
        } else {
            this.end();
        }
    }

    update() {
        // the body of the old 10ms game loop: move, collide, the switch, sweep
        this.blocks.forEach((blockInstance) => {
            blockInstance.moveDown();

            if (blockInstance.posY + blockInstance.height < 0) {
                blockInstance.domElement.remove();
                blockInstance.isDead = true;
            }


            if (
                this.player.posX < blockInstance.posX + blockInstance.width &&
                this.player.posX + this.player.width > blockInstance.posX &&
                this.player.posY < blockInstance.posY + blockInstance.height &&
                this.player.posY + this.player.height > blockInstance.posY
            ) {

                blockInstance.isDead = true

                switch (blockInstance.type) {
                    case 0:
                        if (this.player.imageCounter === blockInstance.type) {
                            this.player.imageCounter++;
                            this.player.updatePlayerImage();
                        }
                        break;
                    case 1:
                        if (this.player.imageCounter === blockInstance.type) {
                            this.player.imageCounter++;
                            this.player.updatePlayerImage();
                        }
                        break;
                    case 2:
                        if (this.player.imageCounter === blockInstance.type) {
                            this.player.imageCounter++;
                            this.player.updatePlayerImage();
                        }
                        break;
                    case 3:
                        if (this.player.imageCounter === blockInstance.type) {
                            this.player.imageCounter++;
                            this.player.updatePlayerImage();
                        }
                        break;
                    case 4:
                        if (this.player.imageCounter === blockInstance.type) {
                            this.player.imageCounter++;
                            this.player.updatePlayerImage();
                            //Game over on having all the body parts
                            this.end();
                        }
                        break;
                    case 5:
                        if (this.player.imageCounter > 0) {
                            this.player.imageCounter--;
                            this.player.updatePlayerImage();
                        }
                        break;
                }


                const maxImageCount = 5;
                this.player.imageCounter = Math.min(maxImageCount - 1, this.player.imageCounter);

                this.player.updatePlayerImage();

                //remove blocks from the DOM
                blockInstance.domElement.remove()

            }
        });
        this.blocks = this.blocks.filter((blockInstance) => blockInstance.isDead !== true)

    }

    end() {
        // stop ALL THREE intervals, then go to winner.html or loser.html
        clearInterval(this.loopId);
        clearInterval(this.spawnId);
        clearInterval(this.timerId);

        if (this.player.imageCounter >= 4) {
            window.location.href = "winner.html";
        } else {
            window.location.href = "loser.html";
        }
    }
}


const game = new Game();

document.addEventListener("DOMContentLoaded", function () {
    const greeting = document.getElementById("greeting");
    greeting.style.display = "block";

    document.getElementById("start-button").addEventListener("click", function () {
        greeting.style.display = "none";
        game.start();
    });
});

document.addEventListener("keydown", (e) => {
    if (e.code === 'ArrowLeft') {
        game.player.moveLeft();
    } else if (e.code === 'ArrowRight') {
        game.player.moveRight();
    } else if (e.code === 'Enter') {
        game.player.jump();
    }
});

document.addEventListener("keyup", (e) => {
    if (e.code === 'Enter') {
        game.player.fall();
    }
});  