/* From existing, saved Zhihu research; no new history is inferred. */
(function(){
 var summaries=['纸上列出菜目，再勾选或填写份数，是先把想吃什么交给店员的点单方式。三匠厨房在早茶文章中提到，不少茶楼采用菜单勾选点单。','另一类纸是取点后记账的点心卡：服务员按点心档次在相应位置盖章，最后按印章结算。它记录已经拿取的点心，与事先填写菜目份数的纸单用途不同。','这一桌体验的是填写份数、核对交单、等待上桌的过程。阅读时，可以把“事先下单”和“取点后记账”放在一起比较。'];
 TEA_DECOR_CONTENT['paper-order']={id:'paper-order',name:'点心纸',question:'填写份数的纸单，与盖章记账的点心卡有什么不同？',intro:summaries[0],detail:summaries[1],summary:summaries,scope:'',sources:[{title:'为什么早茶出了粤港就没感觉了？ · 三匠厨房',url:'https://zhuanlan.zhihu.com/p/21399727'},{title:'关于广东传统早茶与点心卡的亲历回答',url:'https://www.zhihu.com/question/2023420406791422348/answer/2025117917784601662'}]};
 document.addEventListener('click',function(e){if(!e.target.closest('[data-paper-reading]'))return;if(window.TeaPaper&&TeaPaper.active)TeaPaper.close();if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();TeaDecorKnowledge.open('paper-order');});
})();
