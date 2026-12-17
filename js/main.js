class Player {
    constructor(){
       this.width = 120;
       this.height = 120;
       this.posX = 50;
       this.posY = 0;
       this.domElement = null;
       //counter player image
       this.imageCounter = 0;
       this.imageFilenames = ["newbod.png", "newbod1.png", "newbod2.png", "newbod3.png", "newbod4.png", "newbod5.png"];
       this.createDomElement();
       this.updatePlayerImage();

      
    }

    createDomElement(){
        this.domElement = document.createElement("div");
        this.domElement.setAttribute("id", "player");
        this.domElement.style.width = this.width + "px";
        this.domElement.style.height = this.height + "px";
        this.domElement.style.left = this.posX + "px";
        this.domElement.style.bottom = this.posY + "px";

        const board = document.getElementById("board");
        board.appendChild(this.domElement);
    }

    updatePlayerImage(){
        const imageName = this.imageFilenames[this.imageCounter];
        this.domElement.style.backgroundImage = `url('./css/${imageName}')`;
    }

    moveLeft() {
        if(this.posX > 0){
          this.posX -= 10;
          this.domElement.style.left = this.posX + "px";
        }
    }

    moveRight() {
        if(this.posX + this.width < 800){
            this.posX += 10;
            this.domElement.style.left = this.posX + "px";
        }
    }

    jump() {
       if(this.posY === 0){
        this.posY += 100;
        this.domElement.style.bottom = this.posY + "px";
       } 
    }

    fall() {
        if(this.posY !== 0){
            this.posY -= 100;
            this.domElement.style.bottom = this.posY + "px";
        }
    }


}

class FallingBlocks {
    constructor() {
        this.width = 60;
        this.height = 90;
        this.posX = Math.floor(Math.random() * (800 - this.width + 1));
        this.posY = 900;
        this.domElement = null;
        this.type = Math.floor(Math.random() * 6);
        this.blockImages = ["block1.png", "block2.png", "block3.png", "block4.png", "block5.png", "block6.png"];
        this.createDomElement();
        this.updateBlockImage();
    }

    createDomElement() {
        this.domElement = document.createElement("div");
        this.domElement.setAttribute("class", "block");
        this.domElement.style.width = this.width + "px";
        this.domElement.style.height = this.height + "px";
        this.domElement.style.left = this.posX + "px";
        this.domElement.style.bottom = this.posY + "px";


        const board = document.getElementById("board");
        board.appendChild(this.domElement);

    }

    updateBlockImage() {
        const bodyName = this.blockImages[this.type];
        this.domElement.style.backgroundImage = `url('./css/${bodyName}')`;
        this.domElement.style.backgroundRepeat = 'no-repeat';
    }

    moveDown() {
        this.posY -= 3;
        this.domElement.style.bottom = this.posY + "px";
    }


}

class Game {
    constructor() {
        // the state: player, blocks array, timeLeft
        this.player = new Player()
        this.fallingBlocks = []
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
        const newBlock = new FallingBlocks();
        this.fallingBlocks.push(newBlock);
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
        this.fallingBlocks.forEach((blockInstance) => {
            blockInstance.moveDown();

            if (blockInstance.posY + blockInstance.height < 0){
                    blockInstance.domElement.remove();
                    blockInstance.isDead = true;
                }


            if(
                this.player.posX < blockInstance.posX + blockInstance.width &&
                this.player.posX + this.player.width > blockInstance.posX &&
                this.player.posY < blockInstance.posY + blockInstance.height &&
                this.player.posY + this.player.height > blockInstance.posY
            ) {

                blockInstance.isDead = true
                    
            switch(blockInstance.type) {
                case 0:
                    if(this.player.imageCounter === blockInstance.type){
                    this.player.imageCounter++;
                    this.player.updatePlayerImage();
                    }
                    break;
                case 1:
                    if(this.player.imageCounter === blockInstance.type){
                    this.player.imageCounter++;
                    this.player.updatePlayerImage();
                    }
                    break;
                case 2:
                    if(this.player.imageCounter === blockInstance.type){
                    this.player.imageCounter++;
                    this.player.updatePlayerImage();
                    }
                    break;
                case 3:
                    if(this.player.imageCounter === blockInstance.type){
                    this.player.imageCounter++;
                    this.player.updatePlayerImage();
                    }
                    break;
                case 4:
                    if(this.player.imageCounter === blockInstance.type){
                    this.player.imageCounter++;
                    this.player.updatePlayerImage();
                    //Game over on having all the body parts
                    this.end();
                    }
                    break;
                case 5:
                    if(this.player.imageCounter > 0){
                        this.player.imageCounter--;
                        this.player.updatePlayerImage();  
                    }
                    break;
            }
                    
                
                const maxImageCount = 5;
                this.player.imageCounter = Math.min(maxImageCount - 1, this.player.imageCounter);

                this.player.updatePlayerImage();
                
                //remove block from the DOM
                blockInstance.domElement.remove()

            }
    });
    this.fallingBlocks = this.fallingBlocks.filter((blockInstance) => blockInstance.isDead !== true)

    }

    end() {
        // stop ALL THREE intervals, then go to winner.html or loser.html
        clearInterval(this.loopId);
        clearInterval(this.spawnId);
        clearInterval(this.timerId);

        if(this.player.imageCounter >= 4) {
            window.location.href = "winner.html";
        } else {
            window.location.href = "loser.html";
        }
        }
    }


const game = new Game();

document.addEventListener("DOMContentLoaded", function() {
    const greeting = document.getElementById("greeting");
    greeting.style.display = "block";

    document.getElementById("start-button").addEventListener("click", function() {
        greeting.style.display = "none";
        game.start();
    });
});

document.addEventListener("keydown", (e) => {
    if(e.code === 'ArrowLeft') {
        game.player.moveLeft();
    } else if(e.code === 'ArrowRight') {
        game.player.moveRight();
    } else if(e.code === 'Enter') {
        game.player.jump();
    } 
});

document.addEventListener("keyup", (e) => {
    if(e.code === 'Enter') {
        game.player.fall();
    }
});  