<?php
declare(strict_types=1);
/** Local development MVP. No outbound messages, scraping, payments or AI calls. */
final class MzMarketPlannerV4 {
 public static function clean(mixed $v,int $limit=500):string {if(!is_scalar($v))return '';return mb_substr(trim(strip_tags((string)$v)),0,$limit);}
 public static function seed(array $job):array {
  $in=json_decode((string)($job['input_json']??''),true);$out=json_decode((string)($job['output_json']??''),true);$in=is_array($in)?$in:[];$out=is_array($out)?$out:[];
  $seed=[];foreach(['skills','audience','resources','time','goal','location'] as $k)$seed[$k]=self::clean($in[$k]??'');
  $strategy=is_array($out['strategy']??null)?$out['strategy']:[];$seed['offer']=self::clean($strategy['offer']??$out['offer']??'');$seed['name']=self::clean($out['name']??'',120);
  return $seed; // Contact fields, reports, HTML and financial/customer records are intentionally excluded.
 }
 public static function plan(array $input,array $bank):array {
  $kind=self::clean($input['kind']??'services',40);$valid=['architecture','design','code','content','photo','food','local','goods','crafts','education','services'];
  if(!in_array($kind,$valid,true))throw new InvalidArgumentException('نوع فعالیت را انتخاب کن.');
  $offer=self::clean($input['offer']??'',160);if($offer==='')throw new InvalidArgumentException('یک محصول یا خدمت مشخص بنویس.');
  $audience=self::clean($input['audience']??'',180);$location=self::clean($input['location']??'',100);$capacity=self::clean($input['capacity']??'',140);
  $minor=($input['adult']??false)!==true;$shop=($input['operatingShop']??false)===true;$choices=[];
  foreach($bank['channels']??[] as $c){if(!in_array($kind,$c['kinds']??[],true)||($c['automaticRecommendation']??true)===false)continue;
   if($minor&&in_array($c['type'],['freelance','product-market','shop-discovery'],true))continue;
   if(($c['requiresOperatingShop']??false)&&!$shop)continue;
   if(($c['requiresExistingAudience']??false)&&self::clean($input['currentChannels']??'')==='')continue;
   if($c['id']==='local-shop'&&preg_match('/آنلاین|online/iu',$location))continue;
   $choices[]=['id'=>$c['id'],'name'=>$c['name'],'why'=>$c['audience'],'source'=>$c['source'],'fees'=>$c['fees'],'condition'=>$c['entry'],'status'=>$c['status'],'checked'=>$c['checked']];
  }
  $priority=['direct-consent'=>0,'existing-audience'=>1,'local-shop'=>2,'karlancer'=>3,'basalam'=>3,'torob'=>4];usort($choices,fn($a,$b)=>($priority[$a['id']]??9)<=>($priority[$b['id']]??9));$choices=array_slice($choices,0,3);
  $buyer=$audience!==''?$audience:match($kind){'photo'=>'فروشنده‌ای که عکس محصول لازم دارد','architecture'=>'مالک یا مجموعه‌ای با نیاز طراحی مشخص','code'=>'کسب‌وکاری با یک کار تکراری کوچک','food'=>'خریدار محلی با نیاز غذایی مشخص','education'=>'یادگیرنده یا مؤسسه‌ای با نیاز آموزشی مشخص',default=>'کسی که همین محصول یا خدمت را لازم دارد'};
  $actions=[['day'=>1,'title'=>'یک نمونهٔ کوچک آماده کن','action'=>'فقط یک نمونه از «'.$offer.'» با دامنه و زمان تحویل روشن؛ توانت را بیشتر از واقع نشان نده.'],['day'=>2,'title'=>'با سه نفر حرف بزن','action'=>'با رضایت سه نفر از گروه «'.$buyer.'»، نیاز و روش فعلی حل مسئله را بپرس؛ هنوز فروش را قطعی فرض نکن.'],['day'=>3,'title'=>'قیمت آزمایشی بنویس','action'=>'زمان، مواد، ارسال، کارمزد و پشتیبانی را حساب کن؛ بعد یک قیمت قابل توضیح پیشنهاد بده.'],['day'=>4,'title'=>'یک کانال را امتحان کن','action'=>'یکی از گزینه‌های واجد شرایط را انتخاب کن؛ ضوابط و هزینهٔ روز را بخوان.'],['day'=>5,'title'=>'پیشنهاد کوتاهت را ارائه کن','action'=>'فقط برای مخاطب موافق بفرست؛ دامنه، قیمت و موعد را روشن بگو.'],['day'=>6,'title'=>'نتیجه را ثبت کن','action'=>'تعداد گفت‌وگو، پاسخ، درخواست و هزینهٔ واقعی را جدا ثبت کن؛ درخواست، فروش و دریافت پول یکی نیستند.'],['day'=>7,'title'=>'ادامه بده یا اصلاح کن','action'=>'اگر نیاز روشن نشد یا هزینه از قیمت بیشتر بود، پیشنهاد را کوچک‌تر یا متوقف کن.']];
  if(self::clean($input['resources']??'')!=='')$actions[0]['action'].=' از امکانات فعلی «'.self::clean($input['resources'],180).'» استفاده کن؛ خرید ابزار تازه پیش‌فرض نیست.';
  if($capacity!=='')$actions[0]['action'].=' تعهد تحویل را در حد «'.$capacity.'» نگه دار.';
  if(preg_match('/تازه|مبتدی|بدون تجربه/u',self::clean($input['experience']??'')))$actions[0]['action'].=' اول یک تمرین کم‌خطر بساز؛ قبل از مهارت کافی تعهد تخصصی نده.';
  if(is_numeric($input['price']??null)&&(float)$input['price']>0)$actions[2]['action'].=' قیمت اعلام‌شده هنوز باید با هزینه و مشتری آزموده شود.';
  if(!is_numeric($input['marketingBudget']??null)||(float)$input['marketingBudget']===0)$actions[3]['action'].=' فعلاً با گفت‌وگوی دارای رضایت شروع کن؛ تبلیغ پولی پیش‌فرض نیست.';
  $intro='سلام، من «'.$offer.'» ارائه می‌دم. اگر این نیاز رو دارید، می‌تونم یک نمونه و دامنه، زمان و قیمت پیشنهادی رو توضیح بدم. مایلید؟';
  return ['mode'=>'rules_mvp_not_ai','kind'=>$kind,'offer'=>$offer,'buyer'=>$buyer,'location'=>$location,'capacity'=>$capacity,'channels'=>$choices,'today'=>array_slice($actions,0,3),'week'=>$actions,'intro'=>$intro,'cooperation'=>'برای مجموعهٔ شما یک آزمون کوچک از «'.$offer.'» پیشنهاد دارم. دامنه، کیفیت، قیمت و مسئولیت‌ها را پیش از شروع توافق کنیم؛ امکان نپذیرفتن پیشنهاد محفوظ است.','ad'=>$offer.'؛ دامنه، قیمت و زمان تحویل بعد از بررسی نیاز شما مشخص می‌شود. برای دیدن نمونه با من هماهنگ کنید.','pricing'=>'کف هزینه = وقت + مواد و ابزار + تحویل + کارمزد + پشتیبانی. حاشیهٔ لازم و مالیات مرتبط جدا بررسی شوند؛ قیمت بازار و تقاضا هنوز تأیید نشده‌اند.','warnings'=>array_values(array_filter([$minor?'این مسیر برای یادگیری است؛ تماس کاری یا تعهد مالی فقط با همراهی سرپرست و رعایت ضوابط سن.':null,in_array($kind,['food','architecture','education'],true)?'مجوز، ایمنی و حدود مسئولیت حرفه‌ای را پیش از قبول سفارش بررسی کن.':null,'این‌ها گزینهٔ آزمون‌اند، نه مشتری یا همکاری تأییدشده؛ فروش تضمین نمی‌شود.']))];
 }
}