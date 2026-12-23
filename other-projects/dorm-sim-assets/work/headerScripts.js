try{
	window.DD_RUM && window.DD_RUM.init({
		clientToken: 'pub729fca334cda9dfb291348fdaa76ca2e',
		applicationId: 'bdc09b53-8053-49c2-b256-1d03409d8d0c',
		site: 'us5.datadoghq.com',
		service: 'aws-nodeserver',
		env: 'aws',
		// Specify a version number to identify the deployed version of your application in Datadog 
		version: '1.1.111', 
		
		allowedTracingUrls: [
			location.href,
			function(url){
				var regx = /(http[s]?:\/\/(?:www\.)?(?:localhost|anglerlights\.com|arcobags\.com|aurayaudio\.com|axlersupports\.com|boltflashes\.com|briliaflashes\.com|chiarofilters\.com|elvidcinema\.com|madebygabor\.com|genaray\.com|gradusgroup\.com|clearashelder\.com|impactstudiolighting\.com|kopulcables\.com|luxlilight\.com|magnustripods\.com|obensupports\.com|pawapower\.com|pearstone\.com|polsenaudio\.com|rayalighting\.com|revocinegear\.com|robussupports\.com|ruggard\.com|senalsound\.com|madebysensei\.com|spieltekgaming\.com|vellogear\.com|vultagear\.com|poweredbywatson\.com|xcellongear\.com|xumausa\.com|zivphotogear\.com)[\:]?(?:3030)?)/;
				var match = url.match(regx);
				if(match){
					// console.log("allowedTracingUrl",url);
					return true;
				}else{
					// console.log("Not allowed tracing",url);
					return false;
				}
			}],
		excludedActivityUrls:[
			/googletagmanager.com/,
			/stripe.com/,
			/google.com/,
			/gstatic.com/,
			/ytimg.com/,
			/youtube.com/,
			/doubleclick.net/,
			/fullstory.com/,
			/google-analytics.com/,
			/cloudflare.com/,
			/googleapis/
		],
		sessionSampleRate: 100,
		sessionReplaySampleRate: 100,
		trackUserInteractions: true,
		trackResources: true,
		trackLongTasks: true,
		trackSessionAcrossSubdomains:true,
		defaultPrivacyLevel: 'mask-user-input',
		storeContextsAcrossPages:true
	});
	if(window.DD_RUM){
		window.DD_RUM.startSessionReplayRecording();
	}
	window.DD_LOGS && window.DD_LOGS.init({
		// clientToken: 'pub9dc23635be402b2ddacb17b30634e9a4',
		// site: 'us5.datadoghq.com',
		clientToken: 'pub729fca334cda9dfb291348fdaa76ca2e',
		applicationId: 'bdc09b53-8053-49c2-b256-1d03409d8d0c',
		site: 'us5.datadoghq.com',
		service: 'aws-nodeserver',
		env: 'aws',
		version: '1.1.111', 
		forwardErrorsToLogs: true,
		forwardReports:"all",
		trackSessionAcrossSubdomains:true,
		sessionSampleRate: 100,
		trackingConsent: 'granted'
	});
}catch(err){
	console.log(err);
}

// v=1.1.111&b=##JSCACHEBUST##