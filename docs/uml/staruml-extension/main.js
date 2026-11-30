'use strict';

exports.init = function () {
  app.commands.register('zombies:convert', function (script) {
    return require(script).convert();
  });
};
