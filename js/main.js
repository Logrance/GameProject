const STEP_MS = 1000 / 60;   // one game step = 1/60 of a second
const MAX_FRAME_MS = 250;    // the most real time we'll catch up in one frame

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

    applyInput(input) {
        if (input.left) this.moveLeft();
        if (input.right) this.moveRight();
        if (input.jump) {
            this.jump();
        } else {
            this.fall();
        }
    }

    addPart() {
        this.imageCounter++
        this.updatePlayerImage()
    }

    loseLimb() {
        if (this.imageCounter > 0) {
            this.imageCounter--
            this.updatePlayerImage()
        }
    }

    updatePlayerImage() {
        const imageName = this.imageFilenames[this.imageCounter];
        this.domElement.style.backgroundImage = `url('./css/${imageName}')`;
    }

    moveLeft() {
        if (this.posX > 0) {
            this.posX -= 5;
            this.updatePosition();
        }
    }

    moveRight() {
        if (this.posX + this.width < 800) {
            this.posX += 5;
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
    constructor(type) {
        const width = 60;
        const posX = Math.floor(Math.random() * (800 - width + 1));
        super(posX, 900, width, 90)
        this.type = type;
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
        this.posY -= 5;
        this.updatePosition();
    }


}

class BodyPart extends FallingBlock {
    constructor(type) {
        super(type)
    }
    onCollide(player) {
        if (player.imageCounter === this.type) {
            player.addPart();
        }
    }
}

class Axe extends FallingBlock {
    constructor() {
        super(5)
    }

    onCollide(player) {
        player.loseLimb();
    }
}

class Game {
    constructor() {
        // the state: player, blocks array, timeLeft
        this.input = { left: false, right: false, jump: false };
        this.player = new Player();
        this.blocks = [];
        this.timeLeft = 60;
        this.frame = 0;
        this.running = false;
        this.lastTime = 0;
        this.accumulator = 0;
    }

    start() {
        // start game loop
        this.running = true;
        this.lastTime = performance.now();
        requestAnimationFrame((now) => this.loop(now));
    }

    loop(now) {
        if (!this.running) return;

        this.accumulator += Math.min(now - this.lastTime, MAX_FRAME_MS);
        this.lastTime = now;

        while (this.running && this.accumulator >= STEP_MS) {
            this.update();
            this.accumulator -= STEP_MS;
        }

        requestAnimationFrame((now) => this.loop(now));
    }

    spawnBlock() {
        const type = Math.floor(Math.random() * 6);
        const newBlock = type === 5 ? new Axe() : new BodyPart(type);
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
        // the body of step of the game: move, collide, sweep
        this.frame++
        if (this.frame % 90 === 0) {
            this.spawnBlock();
        }
        if (this.frame % 60 === 0) {
            this.tick();
        }
        this.player.applyInput(this.input)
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
                blockInstance.domElement.remove();
                blockInstance.onCollide(this.player);

                if (this.player.imageCounter === 5) {
                    this.end();
                }
            }
        });
        this.blocks = this.blocks.filter((blockInstance) => blockInstance.isDead !== true)

    }

    end() {
        this.running = false;

        if (this.player.imageCounter >= 5) {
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

    document.addEventListener("keydown", (e) => {
        if (e.code === 'ArrowLeft') game.input.left = true;
        if (e.code === 'ArrowRight') game.input.right = true;
        if (e.code === 'Enter') game.input.jump = true;
    });

    document.addEventListener("keyup", (e) => {
        if (e.code === 'ArrowLeft') game.input.left = false;
        if (e.code === 'ArrowRight') game.input.right = false;
        if (e.code === 'Enter') game.input.jump = false;
    });

    document.getElementById("start-button").addEventListener("click", function () {
        greeting.style.display = "none";
        game.start();
    });
});