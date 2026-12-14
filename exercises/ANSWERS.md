# Bài làm Ngày 27 · FinOps

Họ tên: Nguyễn Bình An  
Mã sinh viên: 2A202603606

Số liệu dưới đây được chạy offline với giá, dataset và seed của bài tập; không phải chi phí production hay giá API hiện hành. Bài 7 sử dụng fixture riêng, nên baseline eval 92% khác baseline 98,3% của bài 3.

## Bài 1 · Unit economics

1. A (Sonnet) $0,0100/call, B (Haiku) $0,0005/call: B rẻ gấp 20 lần per call. Tuy nhiên A có $15,20/92 = $0,165217/resolved ticket; B có $45,40/70 = $0,648571/resolved ticket, đắt gấp 3,93 lần. B tốn $45 human escalation trên tổng $45,40 (99,12%). RAG request mẫu là $0,0214.
2. Gọi h là giá escalation USD/ticket. (3,2 + 8h)/92 = (0,4 + 30h)/70, suy ra h = 187,2/2200 = $0,08509/ticket. Trên mức này A tốt hơn, dưới mức này B tốt hơn với các giả định còn lại giữ nguyên.
3. Requests served tính cả retry, call lỗi và các ticket không giải quyết được; cost/token không phản ánh tool cost, escalation hay chất lượng. Tối ưu theo hai chỉ số này có thể giảm giá từng call nhưng tăng chi phí cho một outcome thành công. Cần tính tổng chi phí mọi ticket chia cho số ticket agent xử lý thành công.

## Bài 2 · Visibility & attribution

1. Trong 10 log prod của mẫu (không phải toàn bộ tháng), acme đứng đầu $0,1320 (40,8%), lawfirm $0,1160 (35,8%), startup_x $0,04875 (15,1%). Tenant (untagged) $0,0270 (8,3%) làm attribution chưa đầy đủ; không được suy diễn phần đó thuộc tenant nào. Tổng prod $0,32375. Hai log thiếu tag bắt buộc có spend $0,01875 (5,8%); đây là chỉ số khác với nhóm tenant untagged.
2. Gateway gắn user_id từ danh tính đã xác thực (service account cho job hệ thống), feature từ route hoặc metadata đăng ký, model từ model đã chọn; xác thực đủ ba tag không rỗng trước provider call. Chặn hoặc đưa vào luồng xử lý lỗi có hướng dẫn nếu thực sự không thể xác định; ghi audit cho trường hợp thiếu và không gán tenant tùy tiện.
3. Bắt đầu showback để các team xác minh attribution, sửa tag và thống nhất cách phân bổ trước khi chargeback. Rủi ro: không có động lực tài chính trực tiếp, team có thể bỏ qua báo cáo. Dùng owner, budget alert và lịch review để khắc phục.

## Bài 3 · Routing & cascade theo Pareto

1. Với 1.000 ticket seed 42 và gate 90%, ngưỡng 0,6 cho resolution 90,5%, escalation 17,4%, $0,0019943/resolved, giảm 75,64% so với Sonnet-only $0,0081862/resolved (resolution 98,3%).
2. Khi human_cost_usd=1,5, ngưỡng tối ưu trong các cascade là 1,0, resolution 98,3%, $0,0345365/resolved. Tuy nhiên Sonnet-only $0,0341272/resolved vẫn rẻ hơn khoảng 1,20% tính theo baseline. Chi phí escalation lớn làm resolution quan trọng hơn việc tiết kiệm giá model; tại ngưỡng 1,0 mọi ticket trả hai lần call nên nên chọn Sonnet-only nếu được phép chọn baseline.
3. Khi không tính human cost, ngưỡng 1,0 ($0,0085955/resolved) đắt hơn baseline vì mọi ticket đều gọi Haiku rồi Sonnet. Khi tính $1,50 escalation thì mọi ngưỡng quét 0,0–1,0 đều đắt hơn Sonnet-only trong dataset này.
4. Cần eval có nhãn trên traffic production đại diện từng intent/tenant và độ khó, kiểm calibration confidence, lỗi nghiêm trọng, tỷ lệ escalation, retry, tool cost, human cost, p95 latency/TTFT, drift và cost/resolved. Chạy shadow/canary với rollback trước khi ship; không coi seed giả lập là bằng chứng production.

## Bài 4 · Prompt caching

1. Sonnet 5m: (1,25−1)/(1,25−0,05)=20,83%; 1h: (2−1)/(2−0,05)=51,28%. Chọn 1h khi khoảng cách reuse thường vượt TTL 5m nhưng nằm trong 1h, và mức hit thực đo đủ bù write premium. So sánh tổng expected cost hai TTL, không chỉ xét ngưỡng hòa vốn riêng.
2. Order ID thay đổi ở đầu prompt làm cache key thay đổi, nên phần stable phía sau không tạo được prefix hit giữa các order khác nhau; mỗi miss vẫn trả write premium. Mô phỏng 10 order: stable-first 9/10 hit; order-first 2/10 hit (chỉ order lặp), với order luôn khác nhau thì 0 hit.
3. Không cache $0,02140/request ($64.200/tháng); hit 80% $0,01004/request ($30.120/tháng), giảm 53,08%. Output $0,005/request chiếm 49,80% chi phí sau cache. Tiếp theo tối ưu output/reasoning budget, route model phù hợp hoặc giảm call thừa; phải qua eval gate và SLO.
4. Tuỳ chọn llama.cpp: chưa thực hiện vì không có runtime/model phù hợp trong môi trường này. Thiết kế thử nghiệm: cùng model, context, prompt length và 2 layout; warm-up, chạy chuỗi order ID giống nhau, đo cache hit/prefix reuse và p95 TTFT; đối chiếu chất lượng và không suy ra bill từ token giảm nếu chưa đo.

## Bài 5 · Semantic-cache trap

1. Threshold 0,85: 8 hits, 7 false, 1 true, false-hit rate 87,5%; hit rate 50%. Có thể trả nhầm trạng thái đơn, mã giảm giá hoặc thông tin của khách khác. Entity guard còn 1 hit đúng và 0 false trên mẫu này.
2. Threshold 0,95 có 0 hit, 0 false; đây không phải cải thiện hữu ích vì cache không còn tiết kiệm. Ngưỡng 0,90 vẫn có 6 false trong 7 hits. Similarity cao không chứng minh cùng đáp án.
3. Guard dựa vào chữ số không phát hiện phủ định, mốc thời gian viết bằng chữ, thay đổi trạng thái, entity tên riêng hoặc tenant/quyền truy cập khác nhau. Cần key theo tenant/user khi nội dung riêng tư, intent/slot guard, TTL/invalidation và bỏ cache tác vụ nhạy cảm hoặc thay đổi trạng thái.
4. Đã đo thực tế trên 16 cặp với `gemini-embedding-001` (`semantic_cache_gemini_results.txt`): paraphrase đạt 0,930–0,996 (mean 0,963) nhưng near-miss cũng tăng mạnh lên 0,860–0,950 (mean 0,908). Ở ngưỡng 0,85: 16 hits, 8 false (false-hit rate 50%, tức 8/8 near-miss đều lọt bẫy); ở 0,90: 13 hits, 5 false (38%); ở 0,95: 5 hits, 0 false (bỏ sót 3/8 paraphrase). Dù tỉ lệ false-hit trên tổng hit giảm từ 87,5% (offline) xuống 50% nhờ 8/8 paraphrase cùng hit, bẫy near-miss nặng hơn về số tuyệt đối (8/8 so với 7/8 ở 0,85) và độ tự tin cao (tới 0,950 cho "Hủy đơn #55501" vs "#55510"). Bật `entity_guard` ở ngưỡng 0,85–0,90 giữ đủ 8/8 hit đúng và 0 false hit.

## Bài 6 · Log sampling

1. 50.000 log → 8.538 log, giảm 5,86 lần (82,924%), giữ đủ 98/98 ERROR. Với 1M log/ngày và 4KB/log, cost $2,10 → khoảng $0,36/ngày. Thấp hơn 10–100x vì mẫu giữ toàn bộ log của trace WARN/ERROR/chậm/đắt và giữ một phần INFO/DEBUG bình thường; mức giảm phụ thuộc phân phối traffic.
2. Bucket xác định từ trace_id giữ sampling ổn định và có tương quan giữa các log cùng trace. Trace bình thường trong 1% có đủ INFO/DEBUG; trong 1–10% giữ INFO; không tạo các đoạn log rời rạc ngẫu nhiên như sampling độc lập.
3. Latency/cost cuối chỉ biết sau khi trace chạy, head sampling có thể loại trace rồi mới phát hiện chậm, retry đắt hoặc lỗi cuối luồng. Tail sampling phải giữ đủ dữ liệu đến khi biết outcome, có giới hạn buffer và xử lý timeout.
4. Tăng tỷ lệ INFO/DEBUG có kiểm soát theo feature hoặc cửa sổ debug có TTL, lấy mẫu theo cohort và ngân sách, tự hạ khi vượt alert. Không giảm tỷ lệ giữ ERROR/WARN hoặc outlier; không dùng log sampling để giảm số liệu billing đầy đủ.

## Bài 7 · Cut-validation gate

1. Haiku-only rẻ nhất $0,00049/resolved (giảm 94,02% từ $0,00819) nhưng eval 81,8% < 90%, giảm 10,2 điểm % > 2 điểm % cho phép. Cascade 0,6 ($0,00199, tiết kiệm 75,70%) là ứng viên duy nhất PASS: eval 90,5%, p95 latency 3900 ms, TTFT 700 ms (giới hạn 4000/800 ms). Baseline của EX07 là fixture 92%, không đồng nhất với baseline EX03.
2. Scale-to-zero có eval 92% và cost $0,0068 nhưng p95 latency 9400 ms, TTFT 8900 ms. Giữ min replica 1 trong cửa sổ traffic dự kiến, warm-up theo lịch hoặc route request đầu sang pool nóng, scale down khi đủ lâu không có traffic. Đo lại chi phí và p95, không giả định giải pháp chắc chắn qua gate.
3. Order-ID-first có eval 92%, latency/TTFT đạt, nhưng cost $0,0091 > $0,00819 (tăng 11,11%); không có savings. Gate phải loại tối ưu giả kể cả khi SLO đạt. Chuyển stable prefix lên đầu và đo lại.
4. Gắn gate vào CI/config release trước khi merge/thay router hoặc cache policy, kết hợp canary với monitoring và rollback. Exit 0 cho PASS, 1 cho FAIL. Override chỉ do owner sản phẩm và SRE/FinOps có thẩm quyền phê duyệt, có lý do, audit, hạn thời gian và rollback; không cho override tự động hoặc bỏ qua an toàn/chất lượng bắt buộc.
