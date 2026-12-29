var colors = ["green", "red", "yellow", "blue"];
var tons = {green: 262, red: 330, yellow: 392, blue: 523};
var botoes = $(".btn");
var level = 0, passo = 0, recorde = 0;
var lista_cores = [], timers = [], sons = [];
var comecou = false;
var estado = "inicial";
var intervalo = 650;
var audio = null, somLigado = true;

var textos = {
  pt: {
    voltar: "Voltar ao portfólio", nivel: "Nível", recorde: "Recorde",
    instrucao: "Observe a sequência e repita na mesma ordem. Cada nível adiciona uma cor.",
    ajuda: "Teclado: Enter ou espaço para começar; teclas 1 a 4 para jogar.",
    inicial: "Pronto para começar", observe: "Observe", vez: "Sua vez", fim: "Fim de jogo",
    comecar: "Começar", denovo: "Jogar de novo", reiniciar: "Reiniciar",
    somLigado: "Som ligado", somDesligado: "Som desligado", cores: ["Verde", "Vermelho", "Amarelo", "Azul"]
  },
  en: {
    voltar: "Back to portfolio", nivel: "Level", recorde: "Best",
    instrucao: "Watch the sequence and repeat it in the same order. Each level adds a color.",
    ajuda: "Keyboard: Enter or Space to start; keys 1 to 4 to play.",
    inicial: "Ready to start", observe: "Watch", vez: "Your turn", fim: "Game over",
    comecar: "Start", denovo: "Play again", reiniciar: "Restart",
    somLigado: "Sound on", somDesligado: "Sound off", cores: ["Green", "Red", "Yellow", "Blue"]
  }
};

var idioma = new URLSearchParams(window.location.search).get("lang") || navigator.language || "pt";
idioma = idioma.toLowerCase().split("-")[0] == "pt" ? "pt" : "en";

try {
  recorde = parseInt(localStorage.getItem("simon-recorde")) || 0;
} catch (e) {
  // Sem localStorage, o recorde fica só enquanto a página estiver aberta.
}
function atualizar() {
  var t = textos[idioma];
  $("html").attr("lang", idioma == "pt" ? "pt-BR" : "en");
  $("[data-texto]").each(function() {
    $(this).text(t[$(this).attr("data-texto")]);
  });
  $("#level-title").text(level);
  $("#recorde").text(recorde);
  $("#status").text(t[estado]);
  var textoBotao = t.comecar;
  if (comecou) textoBotao = t.reiniciar;
  if (estado == "fim") textoBotao = t.denovo;
  $("#iniciar").text(textoBotao).toggleClass("secundario", comecou);
  $("#som").text(somLigado ? t.somLigado : t.somDesligado);
  $("#idioma").text(idioma == "pt" ? "EN" : "PT")
    .attr("lang", idioma == "pt" ? "en" : "pt-BR")
    .attr("aria-label", idioma == "pt" ? "Switch to English" : "Mudar para português");
  for (var i = 0; i < colors.length; i++) {
    $("#" + colors[i]).attr("aria-label", t.cores[i] + ", " + (i + 1));
  }
}
// Guarda os tempos agendados para cancelar tudo ao errar ou reiniciar.
function esperar(funcao, tempo) {
  timers.push(setTimeout(funcao, tempo));
}
function limpar() {
  for (var i = 0; i < timers.length; i++) {
    clearTimeout(timers[i]);
  }
  timers = [];
  botoes.removeClass("pressed aceso");
  pararSons();
}
function iniciar() {
  prepararAudio();
  limpar();
  level = 0;
  passo = 0;
  lista_cores = [];
  comecou = true;
  $("body").removeClass("game-over");
  proximoNivel();
}
$("#iniciar").on("click", iniciar);

botoes.on("click", function() {
  if (!comecou || estado != "vez") return;
  prepararAudio();
  var cor = $(this).attr("id");
  animar(cor);
  if (cor == lista_cores[passo]) {
    tocar(cor);
    passo += 1;
    if (passo == level) proximoNivel();
  } else {
    gameOver();
  }
});

$(document).on("keydown", function(evento) {
  if (evento.ctrlKey || evento.altKey || evento.metaKey) return;
  var tecla = evento.key;
  var alvo = evento.target;
  if (tecla == "Enter" || tecla == " ") {
    if (alvo.id == "som" || alvo.id == "idioma" || alvo.tagName == "A") return;
    if (!comecou || alvo.id == "iniciar") {
      evento.preventDefault();
      if (!evento.repeat) iniciar();
    }
    return;
  }
  var numero = ["1", "2", "3", "4"].indexOf(tecla);
  if (numero >= 0 && comecou && !evento.repeat) $("#" + colors[numero]).trigger("click");
});

function gameOver() {
  limpar();
  comecou = false;
  estado = "fim";
  tocar("erro");
  $("body").addClass("game-over");
  esperar(function() {
    $("body").removeClass("game-over");
  }, 400);
  atualizar();
}
function proximoNivel() {
  passo = 0;
  level += 1;
  estado = "observe";
  var n = Math.floor(Math.random() * 4);
  lista_cores.push(colors[n]);
  intervalo = Math.max(250, 650 - (level - 1) * 40);
  if (level > recorde) {
    recorde = level;
    try { localStorage.setItem("simon-recorde", recorde); } catch (e) {}
  }
  atualizar();

  // Pausa antes de mostrar a sequência do novo nível.
  for (let i = 0; i < lista_cores.length; i++) {
    esperar(function() {
      animar2(lista_cores[i]);
      tocar(lista_cores[i]);
    }, 900 + intervalo * i);
  }
  esperar(function() {
    estado = "vez";
    atualizar();
  }, 900 + intervalo * lista_cores.length);
}
function animar(cor) {
  $("#" + cor).addClass("pressed");
  esperar(function() {
    $("#" + cor).removeClass("pressed");
  }, 150);
}
function animar2(cor) {
  $("#" + cor).addClass("aceso");
  esperar(function() {
    $("#" + cor).removeClass("aceso");
  }, intervalo * 0.65);
}
function prepararAudio() {
  try {
    var Contexto = window.AudioContext || window.webkitAudioContext;
    if (!Contexto) return;
    if (!audio) audio = new Contexto();
    if (audio.state != "running") audio.resume();
    // Som silencioso para liberar o áudio no iPhone.
    var silencio = audio.createBufferSource();
    silencio.buffer = audio.createBuffer(1, 1, 22050);
    silencio.connect(audio.destination);
    silencio.start(0);
  } catch (e) {}
}
function pararSons() {
  for (var i = 0; i < sons.length; i++) sons[i].disconnect();
  sons = [];
}
function tocar(cor) {
  if (!somLigado || !audio) return;
  var oscilador = audio.createOscillator();
  var volume = audio.createGain();
  var agora = audio.currentTime;
  var duracao = intervalo * 0.65 / 1000;
  if (cor == "erro") {
    oscilador.type = "sawtooth";
    oscilador.frequency.value = 110;
    duracao = 0.45;
  } else {
    oscilador.type = "triangle";
    oscilador.frequency.value = tons[cor];
  }
  volume.gain.setValueAtTime(0.001, agora);
  volume.gain.linearRampToValueAtTime(cor == "erro" ? 0.08 : 0.18, agora + 0.01);
  volume.gain.exponentialRampToValueAtTime(0.001, agora + duracao);
  oscilador.connect(volume);
  volume.connect(audio.destination);
  oscilador.start(agora);
  oscilador.stop(agora + duracao);
  sons.push(oscilador);
}
$("#som").on("click", function() {
  somLigado = !somLigado;
  if (somLigado) prepararAudio();
  else pararSons();
  $("#som").toggleClass("desligado", !somLigado);
  atualizar();
});

$("#idioma").on("click", function() {
  idioma = idioma == "pt" ? "en" : "pt";
  atualizar();
});

atualizar();
