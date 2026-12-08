import os
import glob

def solve():
    input_files = glob.glob('/input/*.in')
    if not input_files:
        return
    input_path = input_files[0]
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    os.makedirs('/output', exist_ok=True)
    output_path = os.path.join('/output', f"{base_name}.out")
    
    with open(input_path, 'rb') as f:
        content = f.read()
        
    if not content:
        return

    tokens = []
    pos = 0
    n_bytes = len(content)
    while pos < n_bytes:
        while pos < n_bytes and content[pos] <= 32:
            pos += 1
        if pos >= n_bytes:
            break
        start = pos
        while pos < n_bytes and content[pos] > 32:
            pos += 1
        tokens.append(int(content[start:pos]))
        
    if not tokens:
        return
        
    it = iter(tokens)
    T = next(it)
    
    out_lines = []
    
    for _ in range(T):
        N = next(it)
        W = next(it)
        
        items = []
        for _ in range(N):
            wt = next(it)
            val = next(it)
            if wt <= W and val > 0:
                items.append((wt, val))
                
        n = len(items)
        if n == 0 or W == 0:
            out_lines.append("0")
            continue
            
        total_wt = sum(w for w, v in items)
        if total_wt <= W:
            out_lines.append(str(sum(v for w, v in items)))
            continue
            
        total_val = sum(v for w, v in items)
        
        cost_cap = n * W
        cost_val = n * total_val
        cost_mit = (1 << (n // 2 + 1)) * 30 if n <= 30 else float('inf')
        
        best_method = 'cap'
        min_cost = cost_cap
        if cost_val < min_cost:
            min_cost = cost_val
            best_method = 'val'
        if cost_mit < min_cost:
            best_method = 'mit'
            
        if best_method == 'cap':
            dp = [0] * (int(W) + 1)
            W_int = int(W)
            for w, v in items:
                w_int = int(w)
                for c in range(W_int, w_int - 1, -1):
                    cand = dp[c - w_int] + v
                    if cand > dp[c]:
                        dp[c] = cand
            out_lines.append(str(dp[W_int]))
            
        elif best_method == 'val':
            MAX_V = int(total_val)
            INF_W = W + 1
            dp = [INF_W] * (MAX_V + 1)
            dp[0] = 0
            for w, v in items:
                for val_sum in range(MAX_V, v - 1, -1):
                    prev = dp[val_sum - v]
                    if prev != INF_W:
                        new_w = prev + w
                        if new_w < dp[val_sum]:
                            dp[val_sum] = new_w
            ans = MAX_V
            while ans > 0 and dp[ans] > W:
                ans -= 1
            out_lines.append(str(ans))
            
        else:
            mid = n // 2
            left_items = items[:mid]
            right_items = items[mid:]
            
            def get_subsets(sub_items):
                subsets = [(0, 0)]
                for w, v in sub_items:
                    new_subsets = []
                    for sw, sv in subsets:
                        new_subsets.append((sw + w, sv + v))
                    subsets.extend(new_subsets)
                return subsets
                
            def prune(subsets):
                subsets.sort(key=lambda x: (x[0], -x[1]))
                pareto = []
                max_v = -1
                for w, v in subsets:
                    if v > max_v:
                        pareto.append((w, v))
                        max_v = v
                return pareto
                
            left_subsets = prune(get_subsets(left_items))
            right_subsets = prune(get_subsets(right_items))
            
            right_weights = [x[0] for x in right_subsets]
            right_vals = [x[1] for x in right_subsets]
            
            m_right = len(right_vals)
            pref_max_vals = [0] * m_right
            cur_max = -1
            for i in range(m_right):
                if right_vals[i] > cur_max:
                    cur_max = right_vals[i]
                pref_max_vals[i] = cur_max
                
            max_total = 0
            for lw, lv in left_subsets:
                rem = W - lw
                if rem < 0:
                    continue
                
                low = 0
                high = m_right - 1
                idx = -1
                while low <= high:
                    mid_idx = (low + high) // 2
                    if right_weights[mid_idx] <= rem:
                        idx = mid_idx
                        low = mid_idx + 1
                    else:
                        high = mid_idx - 1
                        
                if idx != -1:
                    total = lv + pref_max_vals[idx]
                    if total > max_total:
                        max_total = total
                elif lw <= W:
                    if lv > max_total:
                        max_total = lv
                        
            out_lines.append(str(max_total))
            
    with open(output_path, 'w') as f:
        f.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    solve()
