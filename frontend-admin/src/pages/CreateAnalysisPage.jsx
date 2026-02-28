import { Form, Input, Select, Button, message, Spin, Divider } from 'antd'
import { ArrowLeftOutlined, ExperimentOutlined } from '@ant-design/icons'
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { signatureApi, analysisApi } from '../api/client'

const LANGUAGES = [
  { label: 'C', value: 'c' },
  { label: 'C++', value: 'c++' },
  { label: 'Python', value: 'python' },
  { label: 'Java', value: 'java' },
  { label: 'C#', value: 'c#' },
  { label: 'Rust', value: 'rust' },
  { label: 'Perl', value: 'perl' },
]

// 测试数据
const TEST_DATA = {
  name: '测试分析任务 - MbedTLS扫描',
  language: 'c',
  code_path: '/app/test_code',
}

export default function CreateAnalysisPage() {
  const navigate = useNavigate()
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [sigFiles, setSigFiles] = useState([])
  const [sigLoading, setSigLoading] = useState(true)

  useEffect(() => {
    signatureApi.list(1, 100)
      .then((res) => setSigFiles(res.data.items))
      .finally(() => setSigLoading(false))
  }, [])

  const onFinish = async (values) => {
    setLoading(true)
    try {
      const res = await analysisApi.create(values)
      message.success('分析任务创建成功')
      navigate(`/analyses/${res.data.task.id}`)
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false)
    }
  }

  // 填充测试数据
  const fillTestData = () => {
    form.setFieldsValue({
      ...TEST_DATA,
      signature_file_ids: sigFiles.length > 0 ? [sigFiles[0].id] : [],
    })
    message.info('已填充测试数据')
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div className="page-header" style={{ display: 'flex', alignItems: 'center', gap: 12, width: '100%', maxWidth: 640, marginBottom: 24 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/analyses')}>返回</Button>
        <h2 style={{ margin: 0 }}>新建分析任务</h2>
      </div>

      <div style={{ background: 'white', borderRadius: 12, padding: 32, width: '100%', maxWidth: 640, boxShadow: '0 2px 8px rgba(0,0,0,0.06)' }}>
        {sigLoading ? (
          <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
        ) : (
          <Form form={form} layout="vertical" onFinish={onFinish} requiredMark="optional">
            <Form.Item name="name" label="任务名称" rules={[{ required: true, message: '请输入任务名称' }]}>
              <Input placeholder="例如：MbedTLS扫描 - 项目A" />
            </Form.Item>

            <Form.Item name="language" label="开发语言" rules={[{ required: true, message: '请选择语言' }]}>
              <Select options={LANGUAGES} placeholder="选择代码语言类型" />
            </Form.Item>

            <Form.Item
              name="code_path"
              label="代码路径"
              rules={[{ required: true, message: '请输入代码路径' }]}
              extra="容器内的绝对路径，例如 /app/scans/my-project"
            >
              <Input placeholder="/app/scans/my-project" />
            </Form.Item>

            <Form.Item
              name="signature_file_ids"
              label="特征文件"
              rules={[{ required: true, message: '请选择至少一个特征文件' }]}
            >
              <Select
                mode="multiple"
                placeholder="选择一个或多个YARA特征文件"
                options={sigFiles.map((s) => ({
                  label: `${s.name} (${s.function_count} 函数)`,
                  value: s.id,
                }))}
              />
            </Form.Item>

            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading} size="large" block>
                开始分析
              </Button>
            </Form.Item>

            <Divider style={{ margin: '16px 0' }}>或</Divider>

            <Button 
              icon={<ExperimentOutlined />} 
              onClick={fillTestData} 
              block
              style={{ marginBottom: 8 }}
            >
              填充测试数据
            </Button>
            <p style={{ textAlign: 'center', color: '#999', fontSize: 12, margin: 0 }}>
              点击上方按钮快速填充测试数据进行体验
            </p>
          </Form>
        )}
      </div>
    </div>
  )
}
